from fastapi import APIRouter, Depends, HTTPException, Response
from app.schemas import AdminStats, CurrentUser
from app.storage import TaskStorage
from app.dependencies import require_admin, get_storage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def admin_stats(
    _: CurrentUser = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
):
    tasks = storage.all_tasks()
    by_status: dict[str, int] = {"todo": 0, "in_progress": 0, "done": 0}
    for t in tasks:
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1
    return AdminStats(total_tasks=len(tasks), by_status=by_status)


@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(
    task_id: int,
    _: CurrentUser = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
):
    if not storage.delete(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)
