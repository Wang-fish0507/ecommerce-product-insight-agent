import csv
import io
import json
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.review import Review
from app.repositories.product_repository import ProductRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ReviewRecord


class ReviewIngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.products = ProductRepository(db)
        self.reviews = ReviewRepository(db)

    def parse_payload(self, filename: str, content: bytes) -> list[ReviewRecord]:
        suffix = filename.lower().split(".")[-1]
        if suffix == "csv":
            return self._parse_csv(content)
        if suffix == "json":
            return self._parse_json(content)
        raise ValueError("Only CSV and JSON files are supported.")

    def _parse_csv(self, content: bytes) -> list[ReviewRecord]:
        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
        return [ReviewRecord(**row) for row in reader]

    def _parse_json(self, content: bytes) -> list[ReviewRecord]:
        payload = json.loads(content.decode("utf-8"))
        if isinstance(payload, dict):
            payload = payload.get("items", [])
        return [ReviewRecord(**item) for item in payload]

    def ingest_records(self, records: list[ReviewRecord]) -> dict:
        imported_reviews = 0
        duplicate_reviews = 0
        product_ids: list[str] = []

        for record in records:
            product = self.products.create_or_update(
                external_product_id=record.product_id,
                name=record.product_name,
                category=record.category,
                brand=record.brand,
            )
            if product.id not in product_ids:
                product_ids.append(product.id)

            if self.reviews.review_exists(product.id, record.comment_id):
                duplicate_reviews += 1
                continue

            self.db.add(
                Review(
                    product_id=product.id,
                    comment_id=record.comment_id,
                    content=record.content,
                    rating=record.rating,
                    created_at=record.created_at or datetime.utcnow(),
                    sku=record.sku,
                    source=record.source or "upload",
                )
            )
            imported_reviews += 1

        self.db.commit()
        return {
            "imported_products": len(product_ids),
            "imported_reviews": imported_reviews,
            "duplicate_reviews": duplicate_reviews,
            "product_ids": product_ids,
        }
