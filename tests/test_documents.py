from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_and_get_document():
    created = client.post("/documents", json={"title": "Notes", "content": "hello"})
    assert created.status_code == 201
    doc_id = created.json()["id"]

    fetched = client.get(f"/documents/{doc_id}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Notes"


def test_empty_title_is_rejected():
    response = client.post("/documents", json={"title": ""})
    assert response.status_code == 422
