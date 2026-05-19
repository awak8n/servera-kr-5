from fastapi import APIRouter, Depends, HTTPException, Response
from typing import Optional

from app.schemas import TaskCreate, TaskOut, TaskStatusUpdate, CurrentUser
from app.storage import TaskStorage
from app.dependencies import get_current_user, get_storage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(
    data: TaskCreate,
    user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.create(data.model_dump(), owner_id=user.id)
    return task


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
    user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    return storage.get_by_owner(user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.get(task_id)
    if task is None or task["owner_id"] != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    body: TaskStatusUpdate,
    user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.get(task_id)
    if task is None or task["owner_id"] != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = storage.update_status(task_id, body.status)
    return updated


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    user: CurrentUser = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.get(task_id)
    if task is None or task["owner_id"] != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)
    return Response(status_code=204)
