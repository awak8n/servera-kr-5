import pytest
from tests.conftest import USER_HEADERS, OTHER_HEADERS


class TestCreateTask:
    def test_create_task_success(self, client, task_payload):
        r = client.post("/tasks", json=task_payload, headers=USER_HEADERS)
        assert r.status_code == 201
        body = r.json()
        assert body["title"] == task_payload["title"]
        assert body["owner_id"] == 10
        assert "id" in body

    def test_create_task_title_too_short(self, client):
        r = client.post("/tasks", json={"title": "ab", "priority": 1}, headers=USER_HEADERS)
        assert r.status_code == 422

    def test_create_task_title_min_valid(self, client):
        r = client.post("/tasks", json={"title": "abc", "priority": 1}, headers=USER_HEADERS)
        assert r.status_code == 201

    def test_create_task_no_auth(self, client, task_payload):
        r = client.post("/tasks", json=task_payload)
        assert r.status_code == 401

    def test_create_task_invalid_user_id(self, client, task_payload):
        r = client.post("/tasks", json=task_payload, headers={"X-User-Id": "abc"})
        assert r.status_code == 401

    def test_create_task_invalid_priority(self, client):
        r = client.post("/tasks", json={"title": "Valid title", "priority": 6}, headers=USER_HEADERS)
        assert r.status_code == 422


class TestListTasks:
    def test_list_own_tasks(self, client, task_payload):
        client.post("/tasks", json=task_payload, headers=USER_HEADERS)
        r = client.get("/tasks", headers=USER_HEADERS)
        assert r.status_code == 200
        assert len(r.json()) == 1

    def test_user_sees_only_own_tasks(self, client, task_payload):
        client.post("/tasks", json=task_payload, headers=USER_HEADERS)
        r = client.get("/tasks", headers=OTHER_HEADERS)
        assert r.json() == []

    def test_filter_by_status(self, client):
        client.post("/tasks", json={"title": "Task 1", "priority": 1, "status": "todo"}, headers=USER_HEADERS)
        client.post("/tasks", json={"title": "Task 2", "priority": 2, "status": "done"}, headers=USER_HEADERS)
        r = client.get("/tasks?status=done", headers=USER_HEADERS)
        result = r.json()
        assert len(result) == 1
        assert result[0]["status"] == "done"

    def test_filter_by_min_priority(self, client):
        client.post("/tasks", json={"title": "Low", "priority": 1}, headers=USER_HEADERS)
        client.post("/tasks", json={"title": "High", "priority": 4}, headers=USER_HEADERS)
        r = client.get("/tasks?min_priority=3", headers=USER_HEADERS)
        result = r.json()
        assert len(result) == 1
        assert result[0]["priority"] == 4

    def test_filter_by_status_and_priority(self, client):
        client.post("/tasks", json={"title": "A", "priority": 5, "status": "todo"}, headers=USER_HEADERS)
        client.post("/tasks", json={"title": "B", "priority": 2, "status": "todo"}, headers=USER_HEADERS)
        r = client.get("/tasks?status=todo&min_priority=4", headers=USER_HEADERS)
        assert len(r.json()) == 1

    def test_empty_list_no_auth(self, client):
        r = client.get("/tasks")
        assert r.status_code == 401


class TestGetTask:
    def test_get_own_task(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.get(f"/tasks/{created['id']}", headers=USER_HEADERS)
        assert r.status_code == 200
        assert r.json()["id"] == created["id"]

    def test_get_nonexistent_task(self, client):
        r = client.get("/tasks/99999", headers=USER_HEADERS)
        assert r.status_code == 404

    def test_get_other_user_task_returns_404(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.get(f"/tasks/{created['id']}", headers=OTHER_HEADERS)
        assert r.status_code == 404


class TestUpdateTaskStatus:
    def test_update_status_success(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.patch(
            f"/tasks/{created['id']}/status",
            json={"status": "done"},
            headers=USER_HEADERS,
        )
        assert r.status_code == 200
        assert r.json()["status"] == "done"

    def test_update_status_invalid_value(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.patch(
            f"/tasks/{created['id']}/status",
            json={"status": "invalid_status"},
            headers=USER_HEADERS,
        )
        assert r.status_code == 422

    def test_update_status_wrong_user(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.patch(
            f"/tasks/{created['id']}/status",
            json={"status": "done"},
            headers=OTHER_HEADERS,
        )
        assert r.status_code == 404


class TestDeleteTask:
    def test_delete_own_task(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.delete(f"/tasks/{created['id']}", headers=USER_HEADERS)
        assert r.status_code == 204

    def test_deleted_task_not_found(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        client.delete(f"/tasks/{created['id']}", headers=USER_HEADERS)
        r = client.get(f"/tasks/{created['id']}", headers=USER_HEADERS)
        assert r.status_code == 404

    def test_delete_nonexistent_task(self, client):
        r = client.delete("/tasks/99999", headers=USER_HEADERS)
        assert r.status_code == 404

    def test_delete_other_user_task(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.delete(f"/tasks/{created['id']}", headers=OTHER_HEADERS)
        assert r.status_code == 404


class TestHealth:
    def test_health_returns_ok(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"
        assert "env" in r.json()
