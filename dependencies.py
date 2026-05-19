from fastapi import Header, HTTPException
from typing import Optional
from app.schemas import CurrentUser
from app.storage import TaskStorage, get_storage as _get_storage


def get_current_user(
    x_user_id: Optional[str] = Header(default=None),
    x_user_role: Optional[str] = Header(default=None),
) -> CurrentUser:
    """Читает X-User-Id и X-User-Role из заголовков."""
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    return CurrentUser(id=user_id, role=x_user_role or "user")


def require_admin(user: CurrentUser = __import__("fastapi").Depends(get_current_user)) -> CurrentUser:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


def get_storage() -> TaskStorage:
    return _get_storage()
