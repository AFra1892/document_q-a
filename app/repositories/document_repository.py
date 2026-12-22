from datetime import UTC, datetime
from itertools import count
from typing import Protocol

from app.schemas import Document, DocumentCreate, DocumentUpdate


class DocumentRepository(Protocol):
    """What any document storage must be able to do."""

    def create(self, payload: DocumentCreate) -> Document: ...

    def list_all(self, skip: int, limit: int, q: str | None) -> list[Document]: ...

    def get(self, doc_id: int) -> Document | None: ...

    def update(self, doc_id: int, payload: DocumentUpdate) -> Document | None: ...

    def delete(self, doc_id: int) -> bool: ...


class InMemoryDocumentRepository:
    """TEMPORARY storage. Replaced by a Postgres repository on Day 10."""

    def __init__(self) -> None:
        self._items: dict[int, Document] = {}
        self._ids = count(1)

    def create(self, payload: DocumentCreate) -> Document:
        doc = Document(
            id=next(self._ids),
            created_at=datetime.now(UTC),
            **payload.model_dump(),
        )
        self._items[doc.id] = doc
        return doc

    def list_all(self, skip: int, limit: int, q: str | None) -> list[Document]:
        items = list(self._items.values())
        if q:
            items = [d for d in items if q.lower() in d.title.lower()]
        return items[skip : skip + limit]

    def get(self, doc_id: int) -> Document | None:
        return self._items.get(doc_id)

    def update(self, doc_id: int, payload: DocumentUpdate) -> Document | None:
        doc = self._items.get(doc_id)
        if doc is None:
            return None
        updated = doc.model_copy(update=payload.model_dump(exclude_unset=True))
        self._items[doc_id] = updated
        return updated

    def delete(self, doc_id: int) -> bool:
        return self._items.pop(doc_id, None) is not None
