from fastapi import Request, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, UserRole
from app.auth import get_user_by_session
from typing import Optional

async def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    session_id = request.cookies.get("session_id")
    if not session_id:
        return None
    
    user_id = get_user_by_session(session_id)
    if not user_id:
        return None
    
    user = db.query(User).filter(User.id == user_id).first()
    return user

async def require_auth(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user)
) -> User:
    if not current_user:
        raise HTTPException(status_code=303, headers={"Location": "/auth/login"})
    return current_user

async def require_admin(
    request: Request,
    current_user: User = Depends(require_auth)
) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Доступ запрещен")
    return current_user
