from app.repositories.document_repository import DocumentRepository
from app.schemas import Document, DocumentCreate, DocumentUpdate


class DocumentService:
    def __init__(self, repo: DocumentRepository) -> None:
        self.repo = repo

    def create(self, payload: DocumentCreate) -> Document:
        return self.repo.create(payload)

    def list_all(self, skip: int, limit: int, q: str | None) -> list[Document]:
        return self.repo.list_all(skip, limit, q)

    def get(self, doc_id: int) -> Document | None:
        return self.repo.get(doc_id)

    def update(self, doc_id: int, payload: DocumentUpdate) -> Document | None:
        return self.repo.update(doc_id, payload)

    def delete(self, doc_id: int) -> bool:
        return self.repo.delete(doc_id)
