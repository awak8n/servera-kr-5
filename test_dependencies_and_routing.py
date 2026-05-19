import pytest
from tests.conftest import USER_HEADERS, ADMIN_HEADERS, OTHER_HEADERS


class TestUsersRouter:

    def test_get_me(self, client):
        r = client.get("/users/me", headers=USER_HEADERS)
        assert r.status_code == 200
        assert r.json()["id"] == 10

    def test_get_me_no_header(self, client):
        r = client.get("/users/me")
        assert r.status_code == 401

    def test_get_me_invalid_header(self, client):
        r = client.get("/users/me", headers={"X-User-Id": "not_a_number"})
        assert r.status_code == 401


class TestAdminRouter:

    def test_admin_stats_forbidden_for_user(self, client):
        r = client.get("/admin/stats", headers=USER_HEADERS)
        assert r.status_code == 403

    def test_admin_stats_no_auth(self, client):
        r = client.get("/admin/stats")
        assert r.status_code == 401

    def test_admin_stats_returns_stats(self, client, task_payload):
        # Создаём задачи от разных пользователей
        client.post("/tasks", json=task_payload, headers=USER_HEADERS)
        client.post("/tasks", json={**task_payload, "title": "Другая задача"}, headers=OTHER_HEADERS)
        client.post("/tasks", json={**task_payload, "title": "Ещё одна", "status": "done"}, headers=USER_HEADERS)

        r = client.get("/admin/stats", headers=ADMIN_HEADERS)
        assert r.status_code == 200
        body = r.json()
        assert body["total_tasks"] == 3
        assert "by_status" in body
        assert body["by_status"]["todo"] == 2
        assert body["by_status"]["done"] == 1

    def test_admin_delete_any_task(self, client, task_payload):
        # Создаём задачу от обычного пользователя
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        # Администратор удаляет чужую задачу
        r = client.delete(f"/admin/tasks/{created['id']}", headers=ADMIN_HEADERS)
        assert r.status_code == 204

    def test_admin_delete_nonexistent(self, client):
        r = client.delete("/admin/tasks/99999", headers=ADMIN_HEADERS)
        assert r.status_code == 404

    def test_user_cannot_delete_via_admin_route(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.delete(f"/admin/tasks/{created['id']}", headers=USER_HEADERS)
        assert r.status_code == 403


class TestTasksPermissions:

    def test_user_cannot_delete_others_task(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.delete(f"/tasks/{created['id']}", headers=OTHER_HEADERS)
        assert r.status_code == 404

    def test_admin_cannot_delete_via_tasks_route(self, client, task_payload):
        """Через /tasks администратор тоже ограничен owner_id."""
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.delete(f"/tasks/{created['id']}", headers=ADMIN_HEADERS)
        assert r.status_code == 404

    def test_admin_can_delete_via_admin_route(self, client, task_payload):
        created = client.post("/tasks", json=task_payload, headers=USER_HEADERS).json()
        r = client.delete(f"/admin/tasks/{created['id']}", headers=ADMIN_HEADERS)
        assert r.status_code == 204


class TestSwaggerTags:
    """Проверяем, что маршруты сгруппированы по тегам в OpenAPI-схеме."""

    def test_openapi_has_tasks_tag(self, client):
        schema = client.get("/openapi.json").json()
        tags = {tag["name"] for tag in schema.get("tags", [])}
        paths = schema["paths"]
        path_tags = {
            tag
            for path_info in paths.values()
            for method_info in path_info.values()
            for tag in method_info.get("tags", [])
        }
        assert "tasks" in path_tags
        assert "users" in path_tags
        assert "admin" in path_tags
