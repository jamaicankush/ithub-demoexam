from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import Application, ApplicationStatus, User
from app.dependencies import require_auth

router = APIRouter(prefix="/applications", tags=["applications"])
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def list_applications(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """Страница со списком заявок пользователя"""
    applications = db.query(Application).filter(Application.user_id == current_user.id).order_by(Application.created_at.desc()).all()
    
    for app in applications:
        can_review = app.status == ApplicationStatus.COMPLETED and not app.review
        setattr(app, 'can_review', can_review)
    
    return templates.TemplateResponse(
        "applications/list.html",
        {"request": request, "applications": applications, "user": current_user}
    )

@router.get("/create", response_class=HTMLResponse)
async def create_application_form(
    request: Request,
    current_user: User = Depends(require_auth)
):
    """Форма создания заявки"""
    courses = [
        "Основы алгоритмизации и программирования",
        "Основы веб-дизайна",
        "Основы проектирования баз данных"
    ]
    return templates.TemplateResponse(
        "applications/create.html",
        {"request": request, "courses": courses}
    )

@router.post("/create", response_class=HTMLResponse)
async def create_application(
    request: Request,
    course_name: str = Form(...),
    start_date: str = Form(...),
    payment_method: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """Создание новой заявки"""
    errors = {}
    
    allowed_courses = [
        "Основы алгоритмизации и программирования",
        "Основы веб-дизайна",
        "Основы проектирования баз данных"
    ]
    if course_name not in allowed_courses:
        errors['course_name'] = 'Некорректное название курса'
    
    try:
        start_date_obj = datetime.strptime(start_date, '%d.%m.%Y')
    except ValueError:
        errors['start_date'] = 'Дата должна быть в формате ДД.ММ.ГГГГ'
    
    if payment_method not in ['наличными', 'переводом по номеру телефона']:
        errors['payment_method'] = 'Некорректный способ оплаты'
    
    if errors:
        courses = allowed_courses
        return templates.TemplateResponse(
            "applications/create.html",
            {"request": request, "errors": errors, "courses": courses, "form_data": {"course_name": course_name, "start_date": start_date, "payment_method": payment_method}}
        )
    
    application = Application(
        user_id=current_user.id,
        course_name=course_name,
        start_date=start_date_obj,
        payment_method=payment_method,
        status=ApplicationStatus.NEW
    )
    
    db.add(application)
    db.commit()
    
    return RedirectResponse(url="/applications", status_code=303)
