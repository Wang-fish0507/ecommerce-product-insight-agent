from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.review import ImportResponse
from app.services.review_ingestion_service import ReviewIngestionService


router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("/import", response_model=ImportResponse)
async def import_reviews(file: UploadFile = File(...), db: Session = Depends(get_db)) -> ImportResponse:
    try:
        content = await file.read()
        service = ReviewIngestionService(db)
        records = service.parse_payload(file.filename or "upload.csv", content)
        return ImportResponse(**service.ingest_records(records))
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
