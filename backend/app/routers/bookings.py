from fastapi import APIRouter, Depends, HTTPException as Err
from fastapi.security import OAuth2PasswordRequestForm as Form
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..core import get_db, need, token, hash_pw, check_pw
from ..models import *
from ..schemas import *
from ..services.common import get, save, profile, me_out, tutor_out, now
from ..services import slot_service, booking_service

r = APIRouter(prefix="/api")
DB, Any_, Admin = Depends(get_db), Depends(need()), Depends(need("admin"))
Student, TutorU = Depends(need("student")), Depends(need("tutor"))

@r.post("/bookings", status_code=201, tags=["Bookings"])
def book(d: BookIn, u=Student, db: Session = DB):
    return booking_service.create_booking(db, u, d)

@r.get("/bookings/mine", tags=["Bookings"])
def mine(u=Depends(need("student", "tutor")), db: Session = DB):
    q = select(Booking).join(Slot).join(Tutor, Tutor.id == Slot.tutor_id)
    q = q.where(Booking.student_id == u.id if u.role == "student" else Tutor.user_id == u.id)
    return [{"id": b.id, "status": b.status, "subject": db.get(Subject, b.subject_id).name,
             "tutor": db.get(Tutor, b.slot.tutor_id).user.name, "student": db.get(User, b.student_id).name,
             "reviewed": db.scalar(select(Review.id).where(Review.booking_id == b.id)) is not None,
             "start_time": b.slot.start_time, "end_time": b.slot.end_time} for b in db.scalars(q)]

@r.patch("/bookings/{id}/status", tags=["Bookings"])
def set_status(id: int, d: Status, u=Depends(need("student", "tutor")), db: Session = DB):
    return booking_service.change_status(db, u, id, d)

@r.post("/reviews", status_code=201, tags=["Reviews"])
def review(d: ReviewIn, u=Student, db: Session = DB):
    return booking_service.add_review(db, u, d)
