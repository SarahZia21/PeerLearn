from fastapi import HTTPException as Err
from sqlalchemy import select
from ..models import *
from datetime import datetime, timezone

now = lambda: datetime.now(timezone.utc)

def get(db, model, id):
    x = db.get(model, id)
    if not x: raise Err(404, f"{model.__name__} not found")
    return x
def save(db, x):
    db.add(x); db.commit(); db.refresh(x); return x
def profile(db, user):
    return db.scalar(select(Tutor).where(Tutor.user_id == user.id))
def me_out(u): return {"id": u.id, "name": u.name, "email": u.email, "role": u.role}
def tutor_out(t):
    return {"id": t.id, "name": t.user.name, "bio": t.bio, "semester": t.semester,
            "rating": t.rating, "approved": t.approved, "subjects": [{"id": s.id, "name": s.name} for s in t.subjects]}
