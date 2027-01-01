from fastapi import HTTPException as Err
from sqlalchemy import select
from ..models import *
from sqlalchemy import func
from .common import get, save, profile, now

def create_slot(db, u, d):
    # row lock stops two parallel requests creating overlapping slots
    t = db.scalar(select(Tutor).where(Tutor.user_id == u.id).with_for_update())
    if not t.approved: raise Err(403, "Waiting for admin approval")
    if not now() < d.start_time < d.end_time: raise Err(422, "Times must be in the future and in order")
    if db.scalar(select(Slot).where(Slot.tutor_id == t.id, ~Slot.deleted, Slot.start_time < d.end_time, Slot.end_time > d.start_time)):
        raise Err(409, "Overlaps another slot")
    return save(db, Slot(tutor_id=t.id, **d.model_dump()))

def remove_slot(db, u, id):
    s = db.get(Slot, id, with_for_update=True)
    if not s or s.deleted: raise Err(404, "Slot not found")
    if s.tutor_id != profile(db, u).id: raise Err(404, "Slot not found")
    if db.scalar(select(Booking).where(Booking.slot_id == id, Booking.status.in_(["pending", "confirmed"]))):
        raise Err(409, "Reject or cancel the active booking first")
    s.deleted = True; db.commit()  # hidden, but booking history and reviews are kept
