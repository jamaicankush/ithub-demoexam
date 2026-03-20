from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

active_sessions = {}

def create_session(user_id: int) -> str:
    import secrets
    session_id = secrets.token_urlsafe(32)
    active_sessions[session_id] = {
        'user_id': user_id,
        'expires_at': datetime.utcnow() + timedelta(hours=24)
    }
    return session_id

def get_user_by_session(session_id: str) -> Optional[int]:
    if session_id not in active_sessions:
        return None
    
    session = active_sessions[session_id]
    if datetime.utcnow() > session['expires_at']:
        del active_sessions[session_id]
        return None
    
    return session['user_id']

def delete_session(session_id: str):
    if session_id in active_sessions:
        del active_sessions[session_id]
