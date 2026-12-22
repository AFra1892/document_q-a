from fastapi import APIRouter
from sqlalchemy import text

from app.dependencies import DbSession

router = APIRouter(tags=["health"])


@router.get("/")
def root():
    return {"message": "DocQA API is running"}


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/health/db")
def health_db(db: DbSession):
    db.execute(text("SELECT 1"))
    return {"database": "ok"}
