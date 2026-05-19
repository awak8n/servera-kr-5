from fastapi import WebSocket
from typing import DefaultDict
from collections import defaultdict


class RoomManager:
    def __init__(self):
        self._rooms: DefaultDict[str, dict[str, WebSocket]] = defaultdict(dict)

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        self._rooms[room_id][username] = websocket
        await self.broadcast(room_id, {
            "type": "join",
            "room_id": room_id,
            "username": username,
        })

    async def disconnect(self, room_id: str, username: str):
        room = self._rooms.get(room_id, {})
        room.pop(username, None)
        if not room:
            self._rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict):
        room = self._rooms.get(room_id, {})
        dead = []
        for uname, ws in list(room.items()):
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(uname)
        for uname in dead:
            room.pop(uname, None)

    def get_users(self, room_id: str) -> list[str]:
        return list(self._rooms.get(room_id, {}).keys())


room_manager = RoomManager()
