from datetime import datetime

from pydantic import BaseModel, Field


class AnalyzeProductRequest(BaseModel):
    product_id: str
    force_refresh: bool = False


class CompareProductsRequest(BaseModel):
    product_ids: list[str] = Field(min_length=2)
    force_refresh: bool = False


class WorkflowStep(BaseModel):
    step: str
    status: str
    detail: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None


class RepresentativeReview(BaseModel):
    text: str
    score: float
    sentiment_label: str
    sentiment_score: float


class ClusterInsight(BaseModel):
    cluster_label: int
    topic_name: str
    review_count: int
    share: float
    sentiment_score: float
    sentiment_label: str
    keywords: list[str]
    representative_reviews: list[RepresentativeReview]
    risk_score: float


class RecommendationPayload(BaseModel):
    recommendation: str
    overall_score: float
    summary: str
    reasons: list[str]
    risks: list[str]
    suggested_actions: list[str]


class ProductInsightPayload(BaseModel):
    product_id: str
    product_name: str
    review_count: int
    summary: str
    top_strengths: list[str]
    top_weaknesses: list[str]
    high_risk_issues: list[dict]
    user_focuses: list[str]
    suitable_for: list[str]
    unsuitable_for: list[str]
    purchase_concerns: list[str]
    improvement_opportunities: list[str]
    clusters: list[ClusterInsight]
    recommendation: RecommendationPayload
    workflow_trace: list[WorkflowStep]
    generated_at: datetime


class ComparisonDimension(BaseModel):
    title: str
    winner_product_id: str | None = None
    detail: str


class ComparePayload(BaseModel):
    product_ids: list[str]
    highlights: list[ComparisonDimension]
    strength_diff: dict[str, list[str]]
    weakness_diff: dict[str, list[str]]
    audience_diff: dict[str, list[str]]
    negative_intensity: dict[str, float]
    recommendation_matrix: dict[str, RecommendationPayload]
    summary: str
    generated_at: datetime


class AnalysisRunRead(BaseModel):
    id: str
    run_type: str
    status: str
    product_ids: list[str]
    summary: str | None = None
    recommendation: str | None = None
    overall_score: float | None = None
    started_at: datetime
    completed_at: datetime | None = None
