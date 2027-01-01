from fastapi import HTTPException as Err
from sqlalchemy import select
from ..models import *
from sqlalchemy import func
from .common import get, save, profile, now

def create_booking(db, u, d):
    s = db.get(Slot, d.slot_id, with_for_update=True)
    if not s or s.deleted: raise Err(404, "Slot not found")
    t = db.get(Tutor, s.tutor_id)
    if not t.approved or s.start_time <= now() or d.subject_id not in [x.id for x in t.subjects]:
        raise Err(409, "Slot not available for this subject")
    return save(db, Booking(student_id=u.id, **d.model_dump()))

def change_status(db, u, id, d):
    b = get(db, Booking, id)
    owner = db.get(Tutor, b.slot.tutor_id).user_id if u.role == "tutor" else b.student_id
    if owner != u.id: raise Err(404, "Booking not found")
    allowed = {"pending": {"confirmed", "cancelled"}, "confirmed": {"completed", "cancelled"}}
    if d.status not in allowed.get(b.status, set()) or (u.role == "student" and d.status != "cancelled"):
        raise Err(409, "Status change not allowed")
    if d.status == "completed" and b.slot.end_time > now(): raise Err(409, "Session has not ended yet")
    b.status = d.status; db.commit(); return {"id": id, "status": b.status}

def add_review(db, u, d):
    b = get(db, Booking, d.booking_id)
    if b.student_id != u.id or b.status != "completed": raise Err(409, "Only your completed bookings")
    db.add(Review(**d.model_dump())); db.flush()
    t = db.get(Tutor, b.slot.tutor_id)
    t.rating = db.scalar(select(func.avg(Review.rating)).join(Booking).join(Slot).where(Slot.tutor_id == t.id))
    db.commit(); return {"tutor_rating": t.rating}
