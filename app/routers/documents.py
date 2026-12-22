from fastapi import APIRouter, HTTPException, status

from app.dependencies import DocumentServiceDep
from app.schemas import Document, DocumentCreate, DocumentUpdate

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=Document, status_code=status.HTTP_201_CREATED)
def create_document(payload: DocumentCreate, service: DocumentServiceDep):
    return service.create(payload)


@router.get("", response_model=list[Document])
def list_documents(
    service: DocumentServiceDep,
    skip: int = 0,
    limit: int = 10,
    q: str | None = None,
):
    return service.list_all(skip, limit, q)


@router.get("/{doc_id}", response_model=Document)
def get_document(doc_id: int, service: DocumentServiceDep):
    doc = service.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.patch("/{doc_id}", response_model=Document)
def update_document(doc_id: int, payload: DocumentUpdate, service: DocumentServiceDep):
    doc = service.update(doc_id, payload)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: int, service: DocumentServiceDep):
    if not service.delete(doc_id):
        raise HTTPException(status_code=404, detail="Document not found")
