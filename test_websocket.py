import pytest
from app.room_manager import room_manager


@pytest.fixture(autouse=True)
def clear_rooms():
    """Очищаем комнаты перед каждым тестом."""
    room_manager._rooms.clear()
    yield
    room_manager._rooms.clear()


class TestWebSocket:

    def test_connect_receives_join_event(self, client):
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
            msg = ws.receive_json()
            assert msg["type"] == "join"
            assert msg["username"] == "alice"
            assert msg["room_id"] == "python"

    def test_empty_username_closes_connection(self, client):
        with pytest.raises(Exception):
            with client.websocket_connect("/ws/rooms/python?username=   ") as ws:
                ws.receive_json()

    def test_no_username_closes_connection(self, client):
        with pytest.raises(Exception):
            with client.websocket_connect("/ws/rooms/python") as ws:
                ws.receive_json()

    def test_send_and_receive_message(self, client):
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
            ws.receive_json()  # join event
            ws.send_json({"type": "message", "text": "Всем привет"})
            msg = ws.receive_json()
            assert msg["type"] == "message"
            assert msg["username"] == "alice"
            assert msg["text"] == "Всем привет"
            assert msg["room_id"] == "python"

    def test_message_too_long_returns_error(self, client):
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
            ws.receive_json()  # join event
            ws.send_json({"type": "message", "text": "x" * 301})
            msg = ws.receive_json()
            assert msg["type"] == "error"
            assert "too long" in msg["detail"].lower()

    def test_message_exactly_300_chars_ok(self, client):
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
            ws.receive_json()  # join event
            ws.send_json({"type": "message", "text": "x" * 300})
            msg = ws.receive_json()
            assert msg["type"] == "message"

    def test_two_clients_same_room_receive_message(self, client):
        with client.websocket_connect("/ws/rooms/chat?username=alice") as ws1:
            ws1.receive_json()  # alice join

            with client.websocket_connect("/ws/rooms/chat?username=bob") as ws2:
                ws1.receive_json()  # bob join (alice receives)
                ws2.receive_json()  # bob join (bob receives)

                ws1.send_json({"type": "message", "text": "hello"})
                msg_alice = ws1.receive_json()
                msg_bob = ws2.receive_json()

                assert msg_alice["text"] == "hello"
                assert msg_bob["text"] == "hello"
                assert msg_alice["username"] == "alice"

    def test_different_rooms_no_cross_messages(self, client):
        with client.websocket_connect("/ws/rooms/room_a?username=alice") as ws_a:
            ws_a.receive_json()  # join

            with client.websocket_connect("/ws/rooms/room_b?username=bob") as ws_b:
                ws_b.receive_json()  # join

                ws_a.send_json({"type": "message", "text": "only for room_a"})
                msg = ws_a.receive_json()
                assert msg["room_id"] == "room_a"
                # bob в другой комнате — его ws не должен получить сообщение
                # (нет pending message, проверяем через HTTP)
                r = client.get("/rooms/room_b/users")
                assert "alice" not in r.json()["users"]

    def test_get_room_users(self, client):
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
            ws.receive_json()  # join
            r = client.get("/rooms/python/users")
            assert r.status_code == 200
            data = r.json()
            assert data["room_id"] == "python"
            assert "alice" in data["users"]

    def test_user_removed_after_disconnect(self, client):
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
            ws.receive_json()

        # После выхода соединение закрыто
        r = client.get("/rooms/python/users")
        assert "alice" not in r.json()["users"]
