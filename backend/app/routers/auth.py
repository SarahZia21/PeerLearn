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

@r.post("/auth/register", status_code=201, tags=["Authentication"])
def register(d: Register, db: Session = DB):
    u = User(name=d.name, email=d.email.lower(), password_hash=hash_pw(d.password), role=d.role)
    db.add(u); db.flush()
    if d.role == "tutor": db.add(Tutor(user_id=u.id))
    db.commit(); return me_out(u)

@r.post("/auth/login", tags=["Authentication"])
def login(f: Form = Depends(), db: Session = DB):
    u = db.scalar(select(User).where(User.email == f.username.lower()))
    if not u or not u.active or not check_pw(f.password, u.password_hash):
        raise Err(401, "Wrong email or password")
    return {"access_token": token(u.id), "token_type": "bearer"}

@r.get("/users/me", tags=["Users"])
def me(u=Any_): return me_out(u)

@r.put("/users/me", tags=["Users"])
def rename(d: NameIn, u=Any_, db: Session = DB):
    u = db.get(User, u.id); u.name = d.name; db.commit(); return me_out(u)
