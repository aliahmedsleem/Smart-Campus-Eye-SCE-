from fastapi import APIRouter,Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.auth import admin
from app.database import get_db
from app.vision.diagnostics import cached_status
from app.vision.telemetry import timings
from time import monotonic
import psutil
router=APIRouter(tags=["Administration"])
started=monotonic()
@router.get("/system/diagnostics",dependencies=[Depends(admin)])
def diagnostics(db:Session=Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        database="reachable"
    except Exception:
        db.rollback()
        database="unavailable"
    memory=psutil.virtual_memory()
    return {"backend":"reachable","database":database,"uptime_seconds":int(monotonic()-started),"host_cpu_percent":psutil.cpu_percent(interval=.1),"host_memory_percent":memory.percent,"process_rss_bytes":psutil.Process().memory_info().rss,"ai":cached_status(),"performance":timings.summary(),"camera":"browser_managed"}
