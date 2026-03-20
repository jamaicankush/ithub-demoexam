from fastapi import APIRouter, Request, Depends, Form, Query
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import Application, User, ApplicationStatus, UserRole
from app.dependencies import require_admin
from typing import Optional

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="templates")

@router.get("/dashboard", response_class=HTMLResponse)
async def admin_dashboard(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1)
):
    """Панель администратора со всеми заявками"""
    per_page = 10
    
    query = db.query(Application)
    
    if status and status in [s.value for s in ApplicationStatus]:
        query = query.filter(Application.status == status)
    
    if search:
        query = query.join(User).filter(
            or_(
                User.login.contains(search),
                User.full_name.contains(search),
                Application.course_name.contains(search)
            )
        )
    
    total = query.count()
    total_pages = (total + per_page - 1) // per_page
    applications = query.order_by(Application.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    statuses = [s.value for s in ApplicationStatus]
    
    return templates.TemplateResponse(
        "admin/dashboard.html",
        {
            "request": request,
            "applications": applications,
            "current_page": page,
            "total_pages": total_pages,
            "total": total,
            "status": status,
            "search": search,
            "statuses": statuses
        }
    )

@router.post("/application/{application_id}/status")
async def update_application_status(
    request: Request,
    application_id: int,
    status: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Обновление статуса заявки"""
    application = db.query(Application).filter(Application.id == application_id).first()
    
    if not application:
        return RedirectResponse(url="/admin/dashboard", status_code=303)
    
    if status not in [s.value for s in ApplicationStatus]:
        return RedirectResponse(url="/admin/dashboard", status_code=303)
    
    application.status = status
    db.commit()
    
    return RedirectResponse(url="/admin/dashboard", status_code=303)
