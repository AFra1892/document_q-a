from app.repositories.document_repository import InMemoryDocumentRepository
from app.schemas import DocumentCreate
from app.services.document_service import DocumentService


def test_service_creates_and_fetches_document():
    service = DocumentService(InMemoryDocumentRepository())
    created = service.create(DocumentCreate(title="Notes"))
    assert service.get(created.id) == created


def test_service_delete_reports_missing():
    service = DocumentService(InMemoryDocumentRepository())
    assert service.delete(123) is False
