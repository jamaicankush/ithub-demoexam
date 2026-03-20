from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, UserRole
from app.auth import get_password_hash, verify_password, create_session, delete_session
import re

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="templates")

@router.get("/login", response_class=HTMLResponse)
async def login_form(request: Request):
    """Страница авторизации"""
    return templates.TemplateResponse("auth/login.html", {"request": request})

@router.post("/login", response_class=HTMLResponse)
async def login(
    request: Request,
    login: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """Обработка авторизации"""
    user = db.query(User).filter(User.login == login).first()
    
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "error": "Неверный логин или пароль", "login": login}
        )
    
    session_id = create_session(user.id)
    response = RedirectResponse(url="/applications", status_code=303)
    response.set_cookie(key="session_id", value=session_id, httponly=True, max_age=86400)
    
    return response

@router.get("/register", response_class=HTMLResponse)
async def register_form(request: Request):
    """Страница регистрации"""
    return templates.TemplateResponse("auth/register.html", {"request": request})

@router.post("/register", response_class=HTMLResponse)
async def register(
    request: Request,
    login: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    """Обработка регистрации"""
    errors = {}
    
    if len(login) < 6 or not re.match(r'^[a-zA-Z0-9]+$', login):
        errors['login'] = 'Логин должен содержать минимум 6 символов (латиница и цифры)'
    
    if len(password) < 8:
        errors['password'] = 'Пароль должен содержать минимум 8 символов'
    
    if not re.match(r'^[А-Яа-яЁё\s]+$', full_name):
        errors['full_name'] = 'ФИО должно содержать только кириллицу и пробелы'
    
    if not re.match(r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$', phone):
        errors['phone'] = 'Телефон должен быть в формате 8(XXX)XXX-XX-XX'
    
    existing_user = db.query(User).filter(User.login == login).first()
    if existing_user:
        errors['login'] = 'Пользователь с таким логином уже существует'
    
    if errors:
        return templates.TemplateResponse(
            "auth/register.html",
            {"request": request, "errors": errors, "form_data": {"login": login, "full_name": full_name, "phone": phone, "email": email}}
        )
    
    user = User(
        login=login,
        password_hash=get_password_hash(password),
        full_name=full_name,
        phone=phone,
        email=email,
        role=UserRole.USER
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return RedirectResponse(url="/auth/login", status_code=303)

@router.get("/logout")
async def logout(request: Request):
    """Выход из системы"""
    session_id = request.cookies.get("session_id")
    if session_id:
        delete_session(session_id)
    
    response = RedirectResponse(url="/auth/login", status_code=303)
    response.delete_cookie("session_id")
    return response
