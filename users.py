from fastapi import APIRouter, Depends, HTTPException
from app.schemas import CurrentUser
from app.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=CurrentUser)
def get_me(user: CurrentUser = Depends(get_current_user)):
    return user


@router.get("/{user_id}", response_model=CurrentUser)
def get_user(user_id: int, user: CurrentUser = Depends(get_current_user)):
    # Заглушка
    if user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    return CurrentUser(id=user_id, role="user")
