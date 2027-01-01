from fastapi import APIRouter, Depends, HTTPException as Err
from fastapi.security import OAuth2PasswordRequestForm as Form
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..core import get_db, need, token, hash_pw, check_pw
from ..models import *
from ..schemas import *
from ..services.common import get, save, profile, me_out, tutor_out, now
from ..services import slot_service, booking_service

r = APIRouter(prefix="/api", tags=["Admin"])
DB, Any_, Admin = Depends(get_db), Depends(need()), Depends(need("admin"))
Student, TutorU = Depends(need("student")), Depends(need("tutor"))

@r.get("/admin/tutors")
def all_tutors(u=Admin, db: Session = DB): return [tutor_out(t) for t in db.scalars(select(Tutor))]

@r.patch("/admin/tutors/{id}/approve")
def approve(id: int, approved: bool = True, u=Admin, db: Session = DB):
    t = get(db, Tutor, id); t.approved = approved; db.commit(); return tutor_out(t)

@r.get("/admin/users")
def users(u=Admin, db: Session = DB): return [me_out(x) | {"active": x.active} for x in db.scalars(select(User))]

@r.patch("/admin/users/{id}/active")
def set_active(id: int, active: bool, u=Admin, db: Session = DB):
    if id == u.id: raise Err(409, "You cannot deactivate yourself")
    x = get(db, User, id); x.active = active; db.commit(); return {"id": id, "active": active}

@r.get("/admin/stats")
def stats(u=Admin, db: Session = DB):
    per = db.execute(select(Subject.name, func.count(Booking.id)).join(Booking, Booking.subject_id == Subject.id).group_by(Subject.name))
    top = db.scalars(select(Tutor).where(Tutor.approved).order_by(Tutor.rating.desc()).limit(5))
    return {"users": db.scalar(select(func.count(User.id))),
            "bookings_per_subject": [{"subject": n, "count": c} for n, c in per],
            "top_tutors": [tutor_out(t) for t in top]}
