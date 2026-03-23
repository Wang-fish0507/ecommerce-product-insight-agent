from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.review import Review, ReviewChunk


class ReviewRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_by_product(self, product_id: str) -> list[Review]:
        stmt = select(Review).where(Review.product_id == product_id).order_by(Review.imported_at)
        return list(self.db.scalars(stmt))

    def review_exists(self, product_id: str, comment_id: str) -> bool:
        stmt = select(Review.id).where(Review.product_id == product_id, Review.comment_id == comment_id).limit(1)
        return self.db.scalar(stmt) is not None

    def replace_chunks(self, product_id: str, chunks: list[ReviewChunk]) -> None:
        self.db.execute(delete(ReviewChunk).where(ReviewChunk.product_id == product_id))
        for chunk in chunks:
            self.db.add(chunk)
        self.db.flush()
