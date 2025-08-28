from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings
import uuid

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_session_token(session_id: str) -> str:
    """Create a JWT token for session management"""
    expire = datetime.utcnow() + timedelta(minutes=settings.session_expire_minutes)
    to_encode = {"session_id": session_id, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm="HS256")
    return encoded_jwt

def verify_session_token(token: str) -> Optional[str]:
    """Verify JWT token and return session_id"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        session_id: str = payload.get("session_id")
        if session_id is None:
            return None
        return session_id
    except JWTError:
        return None

def generate_session_id() -> str:
    """Generate a unique session ID"""
    return str(uuid.uuid4())