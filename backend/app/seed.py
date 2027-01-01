import os
from sqlalchemy import select
from sqlalchemy.orm import Session
from .core import engine, hash_pw
from .models import User, Subject

with Session(engine) as db:
    email = os.getenv("ADMIN_EMAIL", "admin@peerlearn.app")
    if not db.scalar(select(User).where(User.role == "admin")):
        db.add(User(name="Admin", email=email, role="admin", password_hash=hash_pw(os.environ["ADMIN_PASSWORD"])))
    if not db.scalar(select(Subject)):
        db.add_all([Subject(code="DSA", name="Data Structures"), Subject(code="CAL", name="Calculus")])
    db.commit()
