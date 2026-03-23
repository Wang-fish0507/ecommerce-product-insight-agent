from datetime import datetime

from pydantic import BaseModel, Field


class ReviewRecord(BaseModel):
    product_id: str = Field(..., description="External product id")
    product_name: str
    comment_id: str
    content: str
    rating: float | None = None
    created_at: datetime | None = None
    sku: str | None = None
    brand: str | None = None
    category: str | None = None
    source: str | None = None


class ImportResponse(BaseModel):
    imported_products: int
    imported_reviews: int
    duplicate_reviews: int
    product_ids: list[str]
