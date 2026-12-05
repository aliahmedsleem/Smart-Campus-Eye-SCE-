from fastapi import APIRouter,Depends,Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.auth import admin
from app.database import get_db
from app.models import AuditEvent
router=APIRouter(tags=["Audit"])
@router.get("/audit",dependencies=[Depends(admin)])
def audit(action:str|None=None,offset:int=Query(0,ge=0),db:Session=Depends(get_db)):
    q=select(AuditEvent)
    if action:q=q.where(AuditEvent.action==action)
    return [dict(id=e.id,actor_id=e.actor_id,action=e.action,target_id=e.target_id,created_at=e.created_at.isoformat()+"Z") for e in db.scalars(q.order_by(AuditEvent.id.desc()).offset(offset).limit(100))]
