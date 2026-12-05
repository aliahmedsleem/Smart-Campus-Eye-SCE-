from app.audit import record
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select,delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth import admin,hasher
from app.database import get_db
from app.models import User,SessionToken
router=APIRouter(tags=["User administration"])
class NewUser(BaseModel):
    username:str=Field(min_length=3,max_length=64,pattern=r"^[a-zA-Z0-9_.-]+$")
    password:str=Field(min_length=12,max_length=128)
    role:Literal["admin","security"]="security"
class ChangeUser(BaseModel):
    active:bool
    role:Literal["admin","security"]
class Password(BaseModel):
    password:str=Field(min_length=12,max_length=128)
def view(u):
    return dict(id=u.id,username=u.username,role=u.role,active=u.active)
def target(db,id):
    u=db.get(User,id)
    if not u: raise HTTPException(404,"User not found")
    return u
def revoke(db,id):
    db.execute(delete(SessionToken).where(SessionToken.user_id==id))
@router.get("/users")
def users(offset:int=0,actor=Depends(admin),db:Session=Depends(get_db)):
    return [view(u) for u in db.scalars(select(User).order_by(User.id).offset(max(0,offset)).limit(100))]
@router.post("/users",status_code=201)
def create(body:NewUser,actor=Depends(admin),db:Session=Depends(get_db)):
    u=User(username=body.username.lower(),password_hash=hasher.hash(body.password),role=body.role,active=True)
    db.add(u)
    try: db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,"Username already exists")
    db.refresh(u)
    record(db,actor.id,'user.create',u.id)
    db.commit()
    return view(u)
@router.put("/users/{id}")
def change(id:int,body:ChangeUser,actor=Depends(admin),db:Session=Depends(get_db)):
    u=target(db,id)
    if actor.id==id: raise HTTPException(409,"Cannot change your own role or status")
    if u.role!=body.role or u.active!=body.active:
        u.role=body.role
        u.active=body.active
        revoke(db,id)
        record(db,actor.id,'user.update',id)
        db.commit()
    return view(u)
@router.post("/users/{id}/password")
def reset(id:int,body:Password,actor=Depends(admin),db:Session=Depends(get_db)):
    u=target(db,id)
    if actor.id==id: raise HTTPException(409,"Use the offline administrator password recovery procedure")
    u.password_hash=hasher.hash(body.password)
    revoke(db,id)
    record(db,actor.id,'user.password_reset',id)
    db.commit()
    return {"ok":True}
@router.post("/users/{id}/revoke-sessions")
def revoke_sessions(id:int,actor=Depends(admin),db:Session=Depends(get_db)):
    target(db,id)
    if actor.id==id: raise HTTPException(409,"Use sign out for your own session")
    revoke(db,id)
    record(db,actor.id,"user.sessions_revoked",id)
    db.commit()
    return {"ok":True}
