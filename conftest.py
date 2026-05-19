import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_storage

USER_HEADERS = {"X-User-Id": "10"}
ADMIN_HEADERS = {"X-User-Id": "1", "X-User-Role": "admin"}
OTHER_HEADERS = {"X-User-Id": "99"}


@pytest.fixture(autouse=True)
def clear_storage():
    """Очищает хранилище задач перед каждым тестом."""
    storage = get_storage()
    storage.clear()
    yield
    storage.clear()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def task_payload():
    return {
        "title": "Тестовая задача",
        "description": "Описание",
        "status": "todo",
        "priority": 3,
    }
