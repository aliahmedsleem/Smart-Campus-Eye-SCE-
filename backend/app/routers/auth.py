from app.audit import record
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, SessionToken
from app.auth import current_user, password_valid, issue_token, bearer, digest, hasher

from app.rate_limit import login_limit
router = APIRouter(prefix="/auth", tags=["Authentication"])
DUMMY_HASH = hasher.hash("not-a-real-account-password")

class Login(BaseModel):
    username: str = Field(min_length=1,max_length=80)
    password: str = Field(min_length=1,max_length=256)

@router.post("/login")
def login(data: Login, request: Request, db: Session = Depends(get_db)):
    if not login_limit.allow(request.client.host if request.client else 'unknown'):
        raise HTTPException(429,'Too many login attempts',headers={'Retry-After':'60'})
    user = db.scalar(select(User).where(User.username==data.username.strip().lower()))
    valid = password_valid(data.password, user.password_hash if user else DUMMY_HASH)
    if not valid or not user or not user.active:
        record(db,None,"auth.login_failed",None)
        db.commit()
        raise HTTPException(401,"Invalid credentials")
    return {"access_token":issue_token(db,user),"token_type":"bearer","role":user.role}

@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"username":user.username,"role":user.role}

@router.post("/logout")
def logout(user: User = Depends(current_user), credentials=Depends(bearer), db: Session=Depends(get_db)):
    token=db.get(SessionToken,digest(credentials.credentials))
    if token:
        db.delete(token)
        db.commit()
    return {"status":"ok"}

class PasswordChange(BaseModel):
    current_password:str=Field(min_length=1,max_length=256)
    new_password:str=Field(min_length=12,max_length=128)

@router.post("/password")
def change_password(data:PasswordChange,user:User=Depends(current_user),db:Session=Depends(get_db)):
    if not password_valid(data.current_password,user.password_hash):
        raise HTTPException(400,"Current password incorrect")
    if data.current_password==data.new_password:
        raise HTTPException(400,"Choose a different password")
    user.password_hash=hasher.hash(data.new_password)
    db.execute(delete(SessionToken).where(SessionToken.user_id==user.id))
    record(db,user.id,"auth.password_changed",user.id)
    db.commit()
    return {"status":"ok"}
