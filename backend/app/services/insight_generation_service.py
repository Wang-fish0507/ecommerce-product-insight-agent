class InsightGenerationService:
    def build_product_insight(
        self,
        product_name: str,
        review_count: int,
        clusters: list[dict],
        llm_provider,
    ) -> dict:
        positive_clusters = sorted(
            [cluster for cluster in clusters if cluster["sentiment_score"] >= 0],
            key=lambda item: (item["share"], item["sentiment_score"]),
            reverse=True,
        )
        negative_clusters = sorted(
            [cluster for cluster in clusters if cluster["sentiment_score"] < 0],
            key=lambda item: (item["risk_score"], item["share"]),
            reverse=True,
        )
        strengths = [self._cluster_claim(cluster, positive=True) for cluster in positive_clusters[:3]]
        weaknesses = [self._cluster_claim(cluster, positive=False) for cluster in negative_clusters[:3]]
        high_risk = [
            {
                "topic": cluster["topic_name"],
                "risk_score": round(cluster["risk_score"], 3),
                "detail": f"{cluster['topic_name']} appears in {cluster['share']:.0%} of chunks.",
            }
            for cluster in negative_clusters
            if cluster["risk_score"] >= 0.25
        ][:3]
        user_focuses = [cluster["topic_name"] for cluster in sorted(clusters, key=lambda item: item["share"], reverse=True)[:4]]
        suitable_for = [f"Shoppers who care about {cluster['topic_name'].lower()}" for cluster in positive_clusters[:2]]
        unsuitable_for = [f"Users sensitive to {cluster['topic_name'].lower()}" for cluster in negative_clusters[:2]]
        purchase_concerns = [cluster["topic_name"] for cluster in negative_clusters[:3]]
        improvement_opportunities = [f"Improve {cluster['topic_name'].lower()} experience" for cluster in negative_clusters[:3]]

        payload = {
            "product_name": product_name,
            "review_count": review_count,
            "top_strengths": strengths,
            "top_weaknesses": weaknesses,
            "high_risk_issues": high_risk,
            "user_focuses": user_focuses,
            "suitable_for": suitable_for,
            "unsuitable_for": unsuitable_for,
            "purchase_concerns": purchase_concerns,
            "improvement_opportunities": improvement_opportunities,
        }
        payload["summary"] = llm_provider.summarize_product(payload)
        return payload

    def _cluster_claim(self, cluster: dict, positive: bool) -> str:
        tone = "Users like" if positive else "Users complain about"
        keyword = cluster["keywords"][0] if cluster["keywords"] else cluster["topic_name"]
        return f"{tone} {cluster['topic_name'].lower()} ({keyword})."
