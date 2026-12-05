from app.audit import record
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, SessionToken
from app.auth import current_user, password_valid, issue_token, bearer, digest, hasher

router = APIRouter(prefix="/auth", tags=["Authentication"])
DUMMY_HASH = hasher.hash("not-a-real-account-password")

class Login(BaseModel):
    username: str = Field(min_length=1,max_length=80)
    password: str = Field(min_length=1,max_length=256)

@router.post("/login")
def login(data: Login, db: Session = Depends(get_db)):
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
