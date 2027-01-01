from fastapi import APIRouter, Depends, HTTPException as Err
from fastapi.security import OAuth2PasswordRequestForm as Form
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..core import get_db, need, token, hash_pw, check_pw
from ..models import *
from ..schemas import *
from ..services.common import get, save, profile, me_out, tutor_out, now
from ..services import slot_service, booking_service

r = APIRouter(prefix="/api", tags=["Subjects"])
DB, Any_, Admin = Depends(get_db), Depends(need()), Depends(need("admin"))
Student, TutorU = Depends(need("student")), Depends(need("tutor"))

@r.get("/subjects")
def subjects(u=Any_, db: Session = DB): return db.scalars(select(Subject)).all()

@r.post("/subjects", status_code=201)
def add_subject(d: SubjectIn, u=Admin, db: Session = DB): return save(db, Subject(**d.model_dump()))

@r.put("/subjects/{id}")
def edit_subject(id: int, d: SubjectIn, u=Admin, db: Session = DB):
    s = get(db, Subject, id); s.code, s.name = d.code, d.name; return save(db, s)

@r.delete("/subjects/{id}", status_code=204)
def del_subject(id: int, u=Admin, db: Session = DB):
    db.delete(get(db, Subject, id)); db.commit()
