from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Application, Review, User, ApplicationStatus
from app.dependencies import require_auth

router = APIRouter(prefix="/reviews", tags=["reviews"])
templates = Jinja2Templates(directory="templates")

@router.post("/create", response_class=HTMLResponse)
async def create_review(
    request: Request,
    application_id: int = Form(...),
    rating: int = Form(...),
    text: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """Создание отзыва о курсе"""
    application = db.query(Application).filter(
        Application.id == application_id,
        Application.user_id == current_user.id
    ).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    
    if application.status != ApplicationStatus.COMPLETED:
        return RedirectResponse(url="/applications", status_code=303)
    
    existing_review = db.query(Review).filter(Review.application_id == application_id).first()
    if existing_review:
        return RedirectResponse(url="/applications", status_code=303)
    
    review = Review(
        user_id=current_user.id,
        application_id=application_id,
        rating=rating,
        text=text
    )
    
    db.add(review)
    db.commit()
    
    return RedirectResponse(url="/applications", status_code=303)
