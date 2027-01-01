from fastapi import APIRouter, Depends, HTTPException as Err
from fastapi.security import OAuth2PasswordRequestForm as Form
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..core import get_db, need, token, hash_pw, check_pw
from ..models import *
from ..schemas import *
from ..services.common import get, save, profile, me_out, tutor_out, now
from ..services import slot_service, booking_service

r = APIRouter(prefix="/api", tags=["Slots"])
DB, Any_, Admin = Depends(get_db), Depends(need()), Depends(need("admin"))
Student, TutorU = Depends(need("student")), Depends(need("tutor"))

@r.get("/slots")
def slots(tutor_id: int | None = None, u=Any_, db: Session = DB):
    q = select(Slot).join(Tutor, Tutor.id == Slot.tutor_id).where(~Slot.deleted).order_by(Slot.start_time)
    if u.role == "tutor": q = q.where(Tutor.user_id == u.id)
    else:
        q = q.where(Tutor.approved, Slot.start_time > now(), Slot.id.not_in(select(Booking.slot_id).where(Booking.status != "cancelled")))
        if tutor_id: q = q.where(Slot.tutor_id == tutor_id)
    return db.scalars(q).all()

@r.post("/slots", status_code=201)
def add_slot(d: SlotIn, u=TutorU, db: Session = DB):
    return slot_service.create_slot(db, u, d)

@r.delete("/slots/{id}", status_code=204)
def del_slot(id: int, u=TutorU, db: Session = DB):
    return slot_service.remove_slot(db, u, id)
