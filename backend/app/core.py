import os, time, jwt, bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, DeclarativeBase

URL = os.environ["DATABASE_URL"].replace("postgresql://", "postgresql+psycopg://", 1)
SECRET = os.environ["JWT_SECRET"]
engine = create_engine(URL)
class Base(DeclarativeBase): pass
def get_db():
    with Session(engine) as s: yield s
def hash_pw(p): return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()
def check_pw(p, h): return bcrypt.checkpw(p.encode()[:72], h.encode())
def token(uid): return jwt.encode({"sub": str(uid), "exp": int(time.time()) + 7200}, SECRET, "HS256")
oauth = OAuth2PasswordBearer(tokenUrl="/api/auth/login")
def need(*roles):
    from .models import User
    def dep(t: str = Depends(oauth), db: Session = Depends(get_db)):
        try: u = db.get(User, int(jwt.decode(t, SECRET, ["HS256"])["sub"]))
        except jwt.InvalidTokenError: u = None
        if not u or not u.active: raise HTTPException(401, "Login required")
        if roles and u.role not in roles: raise HTTPException(403, "Not allowed for your role")
        return u
    return dep
