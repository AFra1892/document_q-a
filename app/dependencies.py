from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.document_repository import (
    DocumentRepository,
    InMemoryDocumentRepository,
)
from app.services.document_service import DocumentService

DbSession = Annotated[Session, Depends(get_db)]


@lru_cache
def get_document_repository() -> DocumentRepository:
    # One shared instance, because the temporary storage lives in memory.
    return InMemoryDocumentRepository()


def get_document_service(
    repo: Annotated[DocumentRepository, Depends(get_document_repository)],
) -> DocumentService:
    return DocumentService(repo)


DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]
