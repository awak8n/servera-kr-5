import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import JSONResponse

from app.schemas import HealthResponse, RoomUsers
from app.routers import tasks, users, admin
from app.room_manager import room_manager

app = FastAPI(title="FastAPI КР5")

# Роутеры
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


# Задание 2
@app.get("/health", response_model=HealthResponse, tags=["health"])
def health():
    return HealthResponse(status="ok", env=os.getenv("APP_ENV", "local"))


# Задание 3
MAX_MESSAGE_LEN = 300


@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    username: str = Query(default=""),
):
    # Валидация username
    if not username or not username.strip():
        await websocket.close(code=1008)
        return

    username = username.strip()
    await room_manager.connect(room_id, username, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = data.get("text", "")
                if len(text) > MAX_MESSAGE_LEN:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long",
                    })
                else:
                    await room_manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    })
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username)


@app.get("/rooms/{room_id}/users", response_model=RoomUsers, tags=["rooms"])
def get_room_users(room_id: str):
    return RoomUsers(room_id=room_id, users=room_manager.get_users(room_id))
