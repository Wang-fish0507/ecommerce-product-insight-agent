from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from threading import Lock

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.analysis import ClusterResult, InsightResult
from app.models.review import ReviewChunk
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.analysis import ComparePayload, ProductInsightPayload, RecommendationPayload, WorkflowStep
from app.services.clustering_service import ClusteringService
from app.services.competitor_compare_service import CompetitorCompareService
from app.services.embedding_service import EmbeddingService
from app.services.insight_generation_service import InsightGenerationService
from app.services.llm_provider import build_llm_provider
from app.services.recommendation_service import RecommendationService
from app.services.representative_comment_service import RepresentativeCommentService
from app.services.review_cleaning_service import ReviewCleaningService
from app.services.sentiment_service import SentimentService


@dataclass
class AgentState:
    product_id: str
    product_name: str
    review_count: int = 0
    chunks: list[ReviewChunk] | None = None
    cluster_payloads: list[dict] | None = None
    insight_payload: dict | None = None
    recommendation_payload: dict | None = None


class ProductInsightAgent:
    _analysis_locks: dict[str, Lock] = {}
    _lock_registry_guard = Lock()

    def __init__(self, db: Session, settings: Settings):
        self.db = db
        self.settings = settings
        self.products = ProductRepository(db)
        self.reviews = ReviewRepository(db)
        self.analysis_repo = AnalysisRepository(db)
        self.cleaning = ReviewCleaningService()
        self.embeddings = EmbeddingService(settings)
        self.clustering = ClusteringService()
        self.sentiment = SentimentService()
        self.representatives = RepresentativeCommentService()
        self.insights = InsightGenerationService()
        self.comparator = CompetitorCompareService()
        self.recommendations = RecommendationService()
        self.llm_provider = build_llm_provider(settings)

    def analyze_product(self, product_id: str, force_refresh: bool = False) -> ProductInsightPayload:
        product = self.products.get(product_id)
        if not product:
            raise ValueError("Product not found.")

        if not force_refresh:
            latest_insight = self.analysis_repo.latest_insight_for_product(product_id)
            latest_run = self.analysis_repo.latest_run_for_product(product_id)
            if latest_insight and latest_run:
                return self._build_payload_from_records(product.id, product.name, latest_insight, latest_run)

        analysis_lock = self._get_analysis_lock(product_id)
        with analysis_lock:
            if not force_refresh:
                latest_insight = self.analysis_repo.latest_insight_for_product(product_id)
                latest_run = self.analysis_repo.latest_run_for_product(product_id)
                if latest_insight and latest_run:
                    return self._build_payload_from_records(product.id, product.name, latest_insight, latest_run)

            workflow = self._init_workflow(include_compare=False)
            run = self.analysis_repo.create_run("product", [product_id], workflow_trace=self._serialize_workflow(workflow))
            state = AgentState(product_id=product_id, product_name=product.name)

            try:
                self._set_step(workflow, "data_check", "running", "Checking review sufficiency.")
                reviews = self.reviews.list_by_product(product_id)
                if len(reviews) < self.settings.min_reviews_for_analysis:
                    raise ValueError(f"At least {self.settings.min_reviews_for_analysis} reviews are required for analysis.")
                state.review_count = len(reviews)
                self._set_step(workflow, "data_check", "completed", f"{len(reviews)} reviews ready.")

                self._set_step(workflow, "preprocess", "running", "Cleaning and chunking reviews.")
                chunks: list[ReviewChunk] = []
                for review in reviews:
                    review.cleaned_content = self.cleaning.clean(review.content)
                    sentiment_label, sentiment_score = self.sentiment.analyze(review.cleaned_content, review.rating)
                    review.sentiment_label = sentiment_label
                    review.sentiment_score = sentiment_score
                    for cleaned_chunk in self.cleaning.split_review(review.id, product_id, review.content):
                        chunk_sentiment_label, chunk_sentiment_score = self.sentiment.analyze(cleaned_chunk.cleaned_text, review.rating)
                        chunks.append(
                            ReviewChunk(
                                review_id=review.id,
                                product_id=product_id,
                                chunk_index=cleaned_chunk.chunk_index,
                                raw_text=cleaned_chunk.raw_text,
                                cleaned_text=cleaned_chunk.cleaned_text,
                                sentiment_label=chunk_sentiment_label,
                                sentiment_score=chunk_sentiment_score,
                            )
                        )
                if not chunks:
                    raise ValueError("No meaningful review chunks after cleaning.")
                self.reviews.replace_chunks(product_id, chunks)
                state.chunks = chunks
                self._set_step(workflow, "preprocess", "completed", f"Generated {len(chunks)} clean review chunks.")

                self._set_step(workflow, "clustering", "running", "Embedding and clustering review chunks.")
                texts = [chunk.cleaned_text for chunk in chunks]
                sentiment_scores = [chunk.sentiment_score or 0.0 for chunk in chunks]
                sentiment_labels = [chunk.sentiment_label or "neutral" for chunk in chunks]
                embeddings = self.embeddings.embed(texts)
                labels = self.clustering.cluster(
                    embeddings,
                    sentiment_scores=sentiment_scores,
                    sentiment_labels=sentiment_labels,
                )
                grouped = self.clustering.group_indices(labels)
                cluster_payloads: list[dict] = []
                cluster_records: list[ClusterResult] = []

                for label, indices in grouped.items():
                    cluster_texts = [texts[index] for index in indices]
                    cluster_embeddings = embeddings[indices]
                    cluster_sentiment_labels = [chunks[index].sentiment_label or "neutral" for index in indices]
                    cluster_sentiment_scores = [chunks[index].sentiment_score or 0.0 for index in indices]
                    topic_name, keywords = self.clustering.name_topic(cluster_texts, self.llm_provider)
                    representatives = self.representatives.select(
                        cluster_texts,
                        cluster_embeddings,
                        sentiment_labels=cluster_sentiment_labels,
                        sentiment_scores=cluster_sentiment_scores,
                    )
                    sentiment_score = self.sentiment.aggregate(cluster_sentiment_scores)
                    risk_score = round(
                        sum(self.sentiment.risk_score(texts[index]) for index in indices) / len(indices),
                        3,
                    )
                    cluster_sentiment_label = self.sentiment.label_for_score(sentiment_score)
                    payload = {
                        "cluster_label": label,
                        "topic_name": topic_name,
                        "review_count": len(indices),
                        "share": len(indices) / len(chunks),
                        "sentiment_score": round(sentiment_score, 3),
                        "sentiment_label": cluster_sentiment_label,
                        "keywords": keywords,
                        "representative_reviews": representatives,
                        "risk_score": risk_score,
                    }
                    cluster_payloads.append(payload)
                    cluster_records.append(
                        ClusterResult(
                            analysis_run_id=run.id,
                            product_id=product_id,
                            cluster_label=label,
                            topic_name=topic_name,
                            review_count=payload["review_count"],
                            share=payload["share"],
                            sentiment_score=payload["sentiment_score"],
                            sentiment_label=payload["sentiment_label"],
                            keywords=keywords,
                            representative_reviews=representatives,
                            risk_score=risk_score,
                        )
                    )
                    for index in indices:
                        chunks[index].cluster_label = int(label)
                self.analysis_repo.replace_clusters(run.id, product_id, cluster_records)
                state.cluster_payloads = sorted(cluster_payloads, key=lambda item: item["share"], reverse=True)
                self._set_step(workflow, "clustering", "completed", f"Discovered {len(cluster_payloads)} topics.")

                self._set_step(workflow, "sentiment_risk", "running", "Scoring sentiment and risk.")
                self._set_step(workflow, "sentiment_risk", "completed", "Theme-level sentiment and risk scored.")

                self._set_step(workflow, "representatives", "running", "Selecting representative comments.")
                self._set_step(workflow, "representatives", "completed", "Representative comments attached to each theme.")

                self._set_step(workflow, "insight_generation", "running", "Synthesizing product insight.")
                state.insight_payload = self.insights.build_product_insight(
                    product_name=product.name,
                    review_count=len(reviews),
                    clusters=state.cluster_payloads,
                    llm_provider=self.llm_provider,
                )
                self._set_step(workflow, "insight_generation", "completed", "Product insight generated.")

                self._set_step(workflow, "recommendation", "running", "Computing recommendation.")
                ratings = [review.rating for review in reviews if review.rating is not None]
                average_rating = sum(ratings) / len(ratings) if ratings else None
                state.recommendation_payload = self.recommendations.build(
                    insight=state.insight_payload,
                    clusters=state.cluster_payloads,
                    average_rating=average_rating,
                )
                self._set_step(workflow, "recommendation", "completed", state.recommendation_payload["summary"])

                run.workflow_trace = self._serialize_workflow(workflow)
                run.summary = state.insight_payload["summary"]
                run.overall_score = state.recommendation_payload["overall_score"]
                run.recommendation = state.recommendation_payload["recommendation"]
                run.status = "completed"
                run.completed_at = datetime.utcnow()
                self.analysis_repo.save_insight(
                    InsightResult(
                        analysis_run_id=run.id,
                        product_id=product_id,
                        summary_json=state.insight_payload,
                        recommendation_json=state.recommendation_payload,
                        top_strengths=state.insight_payload["top_strengths"],
                        top_weaknesses=state.insight_payload["top_weaknesses"],
                        risks=state.insight_payload["high_risk_issues"],
                        audience={
                            "suitable_for": state.insight_payload["suitable_for"],
                            "unsuitable_for": state.insight_payload["unsuitable_for"],
                        },
                    )
                )
                self.db.commit()
                return self._payload_from_state(state, workflow)
            except Exception:
                self.db.rollback()
                try:
                    run.status = "failed"
                    run.workflow_trace = self._serialize_workflow(workflow)
                    run.completed_at = datetime.utcnow()
                    self.db.add(run)
                    self.db.commit()
                except Exception:
                    self.db.rollback()
                raise

    def compare_products(self, product_ids: list[str], force_refresh: bool = False) -> ComparePayload:
        workflow = self._init_workflow(include_compare=True)
        run = self.analysis_repo.create_run("compare", product_ids, workflow_trace=self._serialize_workflow(workflow))
        self._set_step(workflow, "compare", "running", "Running product analyses before comparison.")
        product_payloads = [self.analyze_product(product_id, force_refresh=force_refresh) for product_id in product_ids]
        comparison = self.comparator.compare(
            product_insights=[payload.model_dump() for payload in product_payloads],
            recommendation_map={payload.product_id: payload.recommendation.model_dump() for payload in product_payloads},
        )
        self._set_step(workflow, "compare", "completed", comparison["summary"])
        run.workflow_trace = self._serialize_workflow(workflow)
        run.status = "completed"
        run.summary = comparison["summary"]
        run.completed_at = datetime.utcnow()
        self.db.commit()
        return ComparePayload(**comparison, generated_at=datetime.utcnow())

    def _build_payload_from_records(self, product_id: str, product_name: str, insight_record: InsightResult, run) -> ProductInsightPayload:
        clusters = [
            {
                "cluster_label": cluster.cluster_label,
                "topic_name": cluster.topic_name,
                "review_count": cluster.review_count,
                "share": cluster.share,
                "sentiment_score": cluster.sentiment_score,
                "sentiment_label": cluster.sentiment_label,
                "keywords": cluster.keywords,
                "representative_reviews": cluster.representative_reviews,
                "risk_score": cluster.risk_score,
            }
            for cluster in run.clusters
            if cluster.product_id == product_id
        ]
        workflow = [WorkflowStep(**step) for step in (run.workflow_trace or [])]
        summary = insight_record.summary_json
        return ProductInsightPayload(
            product_id=product_id,
            product_name=product_name,
            review_count=summary["review_count"],
            summary=summary["summary"],
            top_strengths=summary["top_strengths"],
            top_weaknesses=summary["top_weaknesses"],
            high_risk_issues=summary["high_risk_issues"],
            user_focuses=summary["user_focuses"],
            suitable_for=summary["suitable_for"],
            unsuitable_for=summary["unsuitable_for"],
            purchase_concerns=summary["purchase_concerns"],
            improvement_opportunities=summary["improvement_opportunities"],
            clusters=clusters,
            recommendation=RecommendationPayload(**insight_record.recommendation_json),
            workflow_trace=workflow,
            generated_at=insight_record.created_at,
        )

    def _payload_from_state(self, state: AgentState, workflow: list[WorkflowStep]) -> ProductInsightPayload:
        summary = state.insight_payload or {}
        return ProductInsightPayload(
            product_id=state.product_id,
            product_name=state.product_name,
            review_count=state.review_count,
            summary=summary["summary"],
            top_strengths=summary["top_strengths"],
            top_weaknesses=summary["top_weaknesses"],
            high_risk_issues=summary["high_risk_issues"],
            user_focuses=summary["user_focuses"],
            suitable_for=summary["suitable_for"],
            unsuitable_for=summary["unsuitable_for"],
            purchase_concerns=summary["purchase_concerns"],
            improvement_opportunities=summary["improvement_opportunities"],
            clusters=state.cluster_payloads or [],
            recommendation=RecommendationPayload(**(state.recommendation_payload or {})),
            workflow_trace=workflow,
            generated_at=datetime.utcnow(),
        )

    def _init_workflow(self, include_compare: bool) -> list[WorkflowStep]:
        steps = [
            "data_check",
            "preprocess",
            "clustering",
            "sentiment_risk",
            "representatives",
            "insight_generation",
            "recommendation",
        ]
        if include_compare:
            steps.append("compare")
        return [WorkflowStep(step=step, status="pending") for step in steps]

    def _set_step(self, workflow: list[WorkflowStep], step_name: str, status: str, detail: str) -> None:
        for step in workflow:
            if step.step == step_name:
                if status == "running":
                    step.started_at = step.started_at or datetime.utcnow()
                if status in {"completed", "failed"}:
                    step.completed_at = datetime.utcnow()
                step.status = status
                step.detail = detail
                break

    def _serialize_workflow(self, workflow: list[WorkflowStep]) -> list[dict]:
        return [step.model_dump(mode="json") for step in workflow]

    @classmethod
    def _get_analysis_lock(cls, product_id: str) -> Lock:
        with cls._lock_registry_guard:
            if product_id not in cls._analysis_locks:
                cls._analysis_locks[product_id] = Lock()
            return cls._analysis_locks[product_id]
