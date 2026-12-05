from app.models import AuditEvent
from app.auth import now
def record(db,actor_id,action,target_id):
    db.add(AuditEvent(actor_id=actor_id,action=action,target_id=target_id,created_at=now()))
