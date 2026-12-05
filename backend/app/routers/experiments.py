import json
from math import ceil
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.auth import admin,now
from app.database import get_db
from app.models import Experiment
from app.audit import record
from app.vision.telemetry import timings
router=APIRouter(tags=["Research"])
class Draft(BaseModel):
    title:str=Field(min_length=1,max_length=120)
    conditions:str=Field(max_length=500)
def summarize(values):
    n=len(values)
    if not n:raise ValueError("Empty snapshot")
    return {"samples":n,"mean_ms":round(sum(values)/n,2),"p95_ms":round(sorted(values)[ceil(n*.95)-1],2),"max_ms":round(max(values),2)}
def view(e,detail=False):
    values=json.loads(e.samples_json)
    return dict(id=e.id,title=e.title,conditions=e.conditions,created_at=e.created_at.isoformat()+"Z",**summarize(values),**({"samples_ms":values} if detail else {}))
@router.post("/experiments",status_code=201)
def save(body:Draft,actor=Depends(admin),db:Session=Depends(get_db)):
    values=timings.snapshot()
    if not values:raise HTTPException(409,"No detection measurements available")
    e=Experiment(title=body.title.strip(),conditions=body.conditions.strip(),samples_json=json.dumps(values),operator_id=actor.id,created_at=now())
    if not e.title:raise HTTPException(422,"Title required")
    db.add(e)
    db.flush()
    record(db,actor.id,"experiment.save",e.id)
    db.commit()
    return view(e)
@router.get("/experiments",dependencies=[Depends(admin)])
def listing(offset:int=Query(0,ge=0),db:Session=Depends(get_db)):
    return [view(e) for e in db.scalars(select(Experiment).order_by(Experiment.id.desc()).offset(offset).limit(50))]
@router.get("/experiments/{id}",dependencies=[Depends(admin)])
def detail(id:int,db:Session=Depends(get_db)):
    e=db.get(Experiment,id)
    if not e:raise HTTPException(404,"Experiment not found")
    return view(e,True)
