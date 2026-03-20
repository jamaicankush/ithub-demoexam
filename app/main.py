from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, HTMLResponse
from app.database import engine, Base
from app.routers import auth, applications, admin, reviews
from app.dependencies import get_current_user

# Создание таблиц
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Корочки.есть", description="Портал для записи на онлайн курсы")

# Подключение статических файлов и шаблонов
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Подключение роутеров
app.include_router(auth.router)
app.include_router(applications.router)
app.include_router(admin.router)
app.include_router(reviews.router)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Главная страница"""
    current_user = await get_current_user(request)
    
    if current_user:
        return RedirectResponse(url="/applications")
    else:
        return RedirectResponse(url="/auth/login")

@app.get("/health")
async def health():
    """Проверка работоспособности"""
    return {"status": "ok"}
