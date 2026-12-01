import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Provide an isolated TestClient backed by a temporary SQLite database."""
    db_file = tmp_path / "test_taskflow.db"
    monkeypatch.setenv("DB_PATH", str(db_file))
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_dashboard_homepage_renders(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "TaskFlow-App" in response.text


def test_create_list_and_get_task(client: TestClient):
    create_resp = client.post(
        "/api/tasks",
        json={"title": "Build Docker image", "priority": "high", "category": "DevOps"},
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["title"] == "Build Docker image"
    assert created["priority"] == "high"
    assert created["category"] == "DevOps"
    assert created["completed"] is False

    list_resp = client.get("/api/tasks")
    assert list_resp.status_code == 200
    tasks = list_resp.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == created["id"]

    get_resp = client.get(f"/api/tasks/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Build Docker image"


def test_blank_title_returns_422(client: TestClient):
    response = client.post("/api/tasks", json={"title": "   "})
    assert response.status_code == 422


def test_toggle_and_filter_tasks(client: TestClient):
    t1 = client.post("/api/tasks", json={"title": "Task One", "priority": "low"}).json()
    t2 = client.post("/api/tasks", json={"title": "Task Two", "priority": "high"}).json()

    toggle_resp = client.patch(f"/api/tasks/{t1['id']}/toggle")
    assert toggle_resp.status_code == 200
    assert toggle_resp.json()["completed"] is True

    active_resp = client.get("/api/tasks?status=active")
    assert active_resp.status_code == 200
    assert [t["id"] for t in active_resp.json()] == [t2["id"]]

    completed_resp = client.get("/api/tasks?status=completed")
    assert completed_resp.status_code == 200
    assert [t["id"] for t in completed_resp.json()] == [t1["id"]]


def test_update_task(client: TestClient):
    created = client.post("/api/tasks", json={"title": "Draft notes"}).json()

    patch_resp = client.patch(
        f"/api/tasks/{created['id']}",
        json={"title": "Finalize notes", "priority": "high", "completed": True},
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["title"] == "Finalize notes"
    assert updated["priority"] == "high"
    assert updated["completed"] is True


def test_delete_task(client: TestClient):
    created = client.post("/api/tasks", json={"title": "Temporary task"}).json()
    task_id = created["id"]

    del_resp = client.delete(f"/api/tasks/{task_id}")
    assert del_resp.status_code == 200
    assert del_resp.json() == {"deleted": True, "id": task_id}

    missing_resp = client.get(f"/api/tasks/{task_id}")
    assert missing_resp.status_code == 404


def test_missing_task_returns_404(client: TestClient):
    assert client.get("/api/tasks/9999").status_code == 404
    assert client.patch("/api/tasks/9999/toggle").status_code == 404
    assert client.delete("/api/tasks/9999").status_code == 404
