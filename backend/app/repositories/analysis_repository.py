from sqlalchemy import delete, desc, select
from sqlalchemy.orm import Session

from app.models.analysis import AnalysisRun, ClusterResult, InsightResult


class AnalysisRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_run(self, run_type: str, product_ids: list[str], workflow_trace: list[dict]) -> AnalysisRun:
        run = AnalysisRun(run_type=run_type, product_ids=product_ids, workflow_trace=workflow_trace, status="running")
        self.db.add(run)
        self.db.flush()
        return run

    def save_insight(self, insight: InsightResult) -> InsightResult:
        self.db.add(insight)
        self.db.flush()
        return insight

    def replace_clusters(self, analysis_run_id: str, product_id: str, clusters: list[ClusterResult]) -> None:
        self.db.execute(
            delete(ClusterResult).where(
                ClusterResult.analysis_run_id == analysis_run_id,
                ClusterResult.product_id == product_id,
            )
        )
        for cluster in clusters:
            self.db.add(cluster)
        self.db.flush()

    def latest_insight_for_product(self, product_id: str) -> InsightResult | None:
        stmt = (
            select(InsightResult)
            .where(InsightResult.product_id == product_id)
            .order_by(desc(InsightResult.created_at))
            .limit(1)
        )
        return self.db.scalar(stmt)

    def latest_run_for_product(self, product_id: str) -> AnalysisRun | None:
        stmt = (
            select(AnalysisRun)
            .join(InsightResult, InsightResult.analysis_run_id == AnalysisRun.id)
            .where(InsightResult.product_id == product_id)
            .order_by(desc(AnalysisRun.completed_at))
            .limit(1)
        )
        return self.db.scalar(stmt)

    def list_recent_runs(self, limit: int = 10) -> list[AnalysisRun]:
        return list(self.db.scalars(select(AnalysisRun).order_by(desc(AnalysisRun.started_at)).limit(limit)))
