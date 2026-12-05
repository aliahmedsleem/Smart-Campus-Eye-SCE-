import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .database import get_db
from .models import User, SessionToken

hasher = PasswordHasher()
bearer = HTTPBearer(auto_error=False)

def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def password_valid(password, encoded):
    try:
        return hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False

def issue_token(db, user):
    token = secrets.token_urlsafe(32)
    db.add(SessionToken(digest=digest(token), user_id=user.id, expires_at=now()+timedelta(hours=8)))
    db.commit()
    return token

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)):
    if not credentials or len(credentials.credentials)>256:
        raise HTTPException(401, "Authentication required")
    session = db.get(SessionToken, digest(credentials.credentials))
    user = db.get(User, session.user_id) if session and session.expires_at>now() else None
    if not user or not user.active:
        raise HTTPException(401, "Invalid or expired session")
    return user

def admin(user: User = Depends(current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Administrator required")
    return user
