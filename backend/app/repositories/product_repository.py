from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.models.analysis import AnalysisRun, InsightResult
from app.models.product import Product
from app.models.review import Review


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_external_id(self, external_product_id: str) -> Product | None:
        return self.db.scalar(select(Product).where(Product.external_product_id == external_product_id))

    def get(self, product_id: str) -> Product | None:
        return self.db.scalar(select(Product).where(Product.id == product_id))

    def list_products(self) -> list[dict]:
        results: list[dict] = []
        products = list(self.db.scalars(select(Product).order_by(Product.created_at.desc())))
        for product in products:
            review_count = self.db.scalar(select(func.count(Review.id)).where(Review.product_id == product.id)) or 0
            latest_run = self.db.scalar(
                select(AnalysisRun)
                .join(InsightResult, InsightResult.analysis_run_id == AnalysisRun.id)
                .where(InsightResult.product_id == product.id)
                .order_by(desc(AnalysisRun.completed_at))
                .limit(1)
            )
            results.append(
                {
                    "id": product.id,
                    "external_product_id": product.external_product_id,
                    "name": product.name,
                    "category": product.category,
                    "brand": product.brand,
                    "review_count": review_count,
                    "latest_recommendation": latest_run.recommendation if latest_run else None,
                    "latest_score": latest_run.overall_score if latest_run else None,
                    "last_analyzed_at": latest_run.completed_at if latest_run else None,
                }
            )
        return results

    def create_or_update(self, external_product_id: str, name: str, category: str | None, brand: str | None) -> Product:
        product = self.get_by_external_id(external_product_id)
        if product:
            product.name = name
            product.category = category or product.category
            product.brand = brand or product.brand
            return product
        product = Product(
            external_product_id=external_product_id,
            name=name,
            category=category,
            brand=brand,
        )
        self.db.add(product)
        self.db.flush()
        return product
