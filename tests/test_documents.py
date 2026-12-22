def test_create_and_get_document(client):
    created = client.post("/documents", json={"title": "Notes", "content": "hello"})
    assert created.status_code == 201
    doc_id = created.json()["id"]

    fetched = client.get(f"/documents/{doc_id}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Notes"


def test_empty_title_is_rejected(client):
    response = client.post("/documents", json={"title": ""})
    assert response.status_code == 422


def test_list_starts_empty(client):
    assert client.get("/documents").json() == []


def test_get_missing_document_returns_404(client):
    assert client.get("/documents/999").status_code == 404


def test_patch_changes_only_sent_fields(client):
    doc = client.post("/documents", json={"title": "Old", "content": "keep me"}).json()
    response = client.patch(f"/documents/{doc['id']}", json={"title": "New"})
    assert response.status_code == 200
    assert response.json()["title"] == "New"
    assert response.json()["content"] == "keep me"


def test_delete_then_get_returns_404(client):
    doc = client.post("/documents", json={"title": "Temp"}).json()
    assert client.delete(f"/documents/{doc['id']}").status_code == 204
    assert client.get(f"/documents/{doc['id']}").status_code == 404


def test_list_filters_by_title(client):
    client.post("/documents", json={"title": "Annual report"})
    client.post("/documents", json={"title": "Shopping list"})
    response = client.get("/documents", params={"q": "report"})
    assert [d["title"] for d in response.json()] == ["Annual report"]
