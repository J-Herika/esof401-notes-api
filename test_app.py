import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert "student_id" in data


def test_get_notes(client):
    res = client.get("/notes")
    assert res.status_code == 200
    assert isinstance(res.get_json()["notes"], list)


def test_create_note_missing_title(client):
    res = client.post("/notes", json={})
    assert res.status_code == 400


def test_create_and_delete_note(client):
    create_res = client.post("/notes", json={"title": "CI Check", "content": "Test note"})
    assert create_res.status_code == 201
    note_id = create_res.get_json()["id"]

    del_res = client.delete(f"/notes/{note_id}")
    assert del_res.status_code == 200


def test_error_endpoint(client):
    res = client.get("/error-test")
    assert res.status_code == 500
