# core/jwt_utils.py
import jwt
from datetime import datetime, timedelta, timezone
from decouple import config
from users.models import User

# Секреты из .env
JWT_SECRET = config('JWT_SECRET')
JWT_REFRESH_SECRET = config('JWT_REFRESH_SECRET')
ALGORITHM = config('JWT_ALGORITHM', default='HS256')

ACCESS_TOKEN_EXPIRE_MINUTES = 60      # короткий
REFRESH_TOKEN_EXPIRE_DAYS = 30        # долгий


def create_access_token(user: User) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # ← ВОТ ГЛАВНОЕ ИСПРАВЛЕНИЕ!
    # Берём роли через related name (userrole_set — маленькими буквами!)
    roles = [ur.role.name for ur in user.user_roles.all()]
    
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "roles": roles,
        # ← Теперь is_staff берём ПРАВИЛЬНО из объекта пользователя
        "is_staff": bool(user.is_staff),
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "access"
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


def create_refresh_token(user: User) -> str:
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": str(user.id),
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "refresh"
    }
    return jwt.encode(payload, JWT_REFRESH_SECRET, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            return None
        return payload
    except jwt.PyJWTError:
        return None


def decode_refresh_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, JWT_REFRESH_SECRET, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            return None
        return payload
    except jwt.PyJWTError:
        return None