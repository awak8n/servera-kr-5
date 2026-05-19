from pydantic import BaseModel, Field
from typing import Optional, Literal


TaskStatus = Literal["todo", "in_progress", "done"]


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = "todo"
    priority: int = Field(..., ge=1, le=5)


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: int
    owner_id: int


class CurrentUser(BaseModel):
    id: int
    role: str = "user"


class AdminStats(BaseModel):
    total_tasks: int
    by_status: dict[str, int]


class HealthResponse(BaseModel):
    status: str
    env: str


class RoomUsers(BaseModel):
    room_id: str
    users: list[str]
