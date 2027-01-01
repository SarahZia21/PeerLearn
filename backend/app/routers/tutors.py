from fastapi import APIRouter, Depends, HTTPException as Err
from fastapi.security import OAuth2PasswordRequestForm as Form
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..core import get_db, need, token, hash_pw, check_pw
from ..models import *
from ..schemas import *
from ..services.common import get, save, profile, me_out, tutor_out, now
from ..services import slot_service, booking_service

r = APIRouter(prefix="/api", tags=["Tutors"])
DB, Any_, Admin = Depends(get_db), Depends(need()), Depends(need("admin"))
Student, TutorU = Depends(need("student")), Depends(need("tutor"))

@r.get("/tutors/me")
def my_profile(u=TutorU, db: Session = DB):
    t = profile(db, u)
    q = select(Review).join(Booking).join(Slot).where(Slot.tutor_id == t.id)
    return tutor_out(t) | {"reviews": [{"id": x.id, "rating": x.rating, "comment": x.comment} for x in db.scalars(q)]}

@r.get("/tutors")
def tutors(subject_id: int | None = None, semester: int | None = None, min_rating: float = 0,
           u=Any_, db: Session = DB):
    q = select(Tutor).where(Tutor.approved, Tutor.rating >= min_rating)
    if subject_id: q = q.where(Tutor.subjects.any(Subject.id == subject_id))
    if semester: q = q.where(Tutor.semester == semester)
    return [tutor_out(t) for t in db.scalars(q)]

@r.put("/tutors/me")
def update_profile(d: Profile, u=TutorU, db: Session = DB):
    t = profile(db, u); t.bio, t.semester = d.bio, d.semester
    t.subjects = [get(db, Subject, i) for i in set(d.subject_ids)]
    return tutor_out(save(db, t))
