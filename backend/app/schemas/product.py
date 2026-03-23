from datetime import datetime

from pydantic import BaseModel


class ProductRead(BaseModel):
    id: str
    external_product_id: str
    name: str
    category: str | None = None
    brand: str | None = None
    review_count: int = 0
    latest_recommendation: str | None = None
    latest_score: float | None = None
    last_analyzed_at: datetime | None = None


class ProductListResponse(BaseModel):
    items: list[ProductRead]
