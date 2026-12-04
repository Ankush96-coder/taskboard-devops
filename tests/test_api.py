"""Automatic tests. Run:  pytest -q
CI (Jenkins / GitLab) runs these on every push. If one fails, the pipeline stops and nothing is deployed."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    # Every test gets its OWN empty database in a temporary folder, so tests never touch real data.
    monkeypatch.setenv("APP_DB", str(tmp_path / "test.db"))
    from app.main import app
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_home_page_is_served(client):
    r = client.get("/")
    assert r.status_code == 200 and "TaskBoard" in r.text


def test_create_list_update_delete(client):
    r = client.post("/api/tasks", json={"title": "Learn Docker"})
    assert r.status_code == 201
    task = r.json()
    assert task["title"] == "Learn Docker" and task["done"] is False

    assert [t["title"] for t in client.get("/api/tasks").json()] == ["Learn Docker"]

    r = client.patch(f"/api/tasks/{task['id']}", json={"done": True})
    assert r.json()["done"] is True

    assert client.delete(f"/api/tasks/{task['id']}").status_code == 204
    assert client.get("/api/tasks").json() == []


def test_empty_title_is_rejected(client):
    assert client.post("/api/tasks", json={"title": ""}).status_code == 422


def test_missing_task_gives_404(client):
    assert client.patch("/api/tasks/999", json={"done": True}).status_code == 404
    assert client.delete("/api/tasks/999").status_code == 404
