from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ROOT_DIR
from app.models.product import Product
from app.services.review_ingestion_service import ReviewIngestionService


def bootstrap_demo_data(db: Session) -> None:
    has_products = db.scalar(select(Product.id).limit(1)) is not None
    if has_products:
        return
    ingestion = ReviewIngestionService(db)
    data_dir = ROOT_DIR / "data"
    for file_path in sorted(data_dir.glob("*.csv")):
        content = Path(file_path).read_bytes()
        records = ingestion.parse_payload(file_path.name, content)
        ingestion.ingest_records(records)
