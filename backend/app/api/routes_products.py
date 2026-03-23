import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.product_insight_agent import ProductInsightAgent
from app.core.config import get_settings
from app.db.session import get_db
from app.repositories.product_repository import ProductRepository
from app.schemas.analysis import ProductInsightPayload
from app.schemas.product import ProductListResponse, ProductRead


router = APIRouter(prefix="/products", tags=["products"])
logger = logging.getLogger(__name__)


@router.get("", response_model=ProductListResponse)
def list_products(db: Session = Depends(get_db)) -> ProductListResponse:
    repository = ProductRepository(db)
    return ProductListResponse(items=[ProductRead(**item) for item in repository.list_products()])


@router.get("/{product_id}/insights", response_model=ProductInsightPayload)
def get_product_insight(product_id: str, db: Session = Depends(get_db)) -> ProductInsightPayload:
    try:
        return ProductInsightAgent(db, get_settings()).analyze_product(product_id, force_refresh=False)
    except ValueError as exc:
        status_code = 404 if str(exc) == "Product not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Failed to load insights for product %s", product_id)
        raise HTTPException(status_code=500, detail="Insight generation failed.") from exc
