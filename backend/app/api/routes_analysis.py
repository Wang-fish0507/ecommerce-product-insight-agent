import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.product_insight_agent import ProductInsightAgent
from app.core.config import get_settings
from app.db.session import get_db
from app.repositories.analysis_repository import AnalysisRepository
from app.schemas.analysis import (
    AnalysisRunRead,
    AnalyzeProductRequest,
    ComparePayload,
    CompareProductsRequest,
    ProductInsightPayload,
)


router = APIRouter(prefix="/analyze", tags=["analysis"])
logger = logging.getLogger(__name__)


@router.post("/product", response_model=ProductInsightPayload)
def analyze_product(request: AnalyzeProductRequest, db: Session = Depends(get_db)) -> ProductInsightPayload:
    try:
        return ProductInsightAgent(db, get_settings()).analyze_product(request.product_id, request.force_refresh)
    except ValueError as exc:
        status_code = 404 if str(exc) == "Product not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Failed to analyze product %s", request.product_id)
        raise HTTPException(status_code=500, detail="Product analysis failed.") from exc


@router.post("/compare", response_model=ComparePayload)
def compare_products(request: CompareProductsRequest, db: Session = Depends(get_db)) -> ComparePayload:
    try:
        return ProductInsightAgent(db, get_settings()).compare_products(request.product_ids, request.force_refresh)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Failed to compare products: %s", request.product_ids)
        raise HTTPException(status_code=500, detail="Product comparison failed.") from exc


@router.get("/runs", response_model=list[AnalysisRunRead])
def list_recent_runs(db: Session = Depends(get_db)) -> list[AnalysisRunRead]:
    repository = AnalysisRepository(db)
    return [AnalysisRunRead.model_validate(run, from_attributes=True) for run in repository.list_recent_runs()]
