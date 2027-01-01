import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from .routers import auth, tutors, subjects, slots, bookings, admin

app = FastAPI(title="PeerLearn API")
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
                   allow_methods=["*"], allow_headers=["*"])
for module in (auth, tutors, subjects, slots, bookings, admin):
    app.include_router(module.r)
@app.exception_handler(IntegrityError)
def conflict(req, exc): return JSONResponse({"detail": "Conflicts with existing data"}, 409)
