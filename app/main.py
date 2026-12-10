from datetime import UTC, datetime
from itertools import count
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import Document, DocumentCreate, DocumentUpdate

app = FastAPI(title="DocQA", version="0.1.0")

# TEMPORARY: in-memory storage. Replaced by Postgres on Day 4.
documents: dict[int, Document] = {}
id_counter = count(1)


@app.get("/")
def root():
    return {"message": "DocQA API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db(db: Annotated[Session, Depends(get_db)]):
    db.execute(text("SELECT 1"))
    return {"database": "ok"}


@app.post(
    "/documents",
    response_model=Document,
    status_code=status.HTTP_201_CREATED,
)
def create_document(payload: DocumentCreate):
    doc = Document(
        id=next(id_counter),
        created_at=datetime.now(UTC),
        **payload.model_dump(),
    )
    documents[doc.id] = doc
    return doc


@app.get("/documents", response_model=list[Document])
def list_documents(skip: int = 0, limit: int = 10, q: str | None = None):
    items = list(documents.values())
    if q:
        items = [d for d in items if q.lower() in d.title.lower()]
    return items[skip : skip + limit]


@app.get("/documents/{doc_id}", response_model=Document)
def get_document(doc_id: int):
    doc = documents.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@app.patch("/documents/{doc_id}", response_model=Document)
def update_document(doc_id: int, payload: DocumentUpdate):
    doc = documents.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    updated = doc.model_copy(update=payload.model_dump(exclude_unset=True))
    documents[doc_id] = updated
    return updated


@app.delete("/documents/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: int):
    if documents.pop(doc_id, None) is None:
        raise HTTPException(status_code=404, detail="Document not found")
