# Run against a test database: DATABASE_URL, JWT_SECRET set, after `alembic upgrade head`
import uuid
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.core import engine, hash_pw
from app.main import app
from app.models import User
c = TestClient(app)

def account(role):
    email = f"{uuid.uuid4().hex}@x.com"
    if role == "admin":
        with Session(engine) as db:
            db.add(User(name="Admin", email=email, role=role, password_hash=hash_pw("password123"))); db.commit()
    else:
        c.post("/api/auth/register", json={"name": role, "email": email, "password": "password123", "role": role})
    t = c.post("/api/auth/login", data={"username": email, "password": "password123"}).json()["access_token"]
    return {"Authorization": f"Bearer {t}"}

def test_cancelled_slot_can_be_rebooked():
    admin, tutor, s1, s2 = (account(r) for r in ("admin", "tutor", "student", "student"))
    sub = c.post("/api/subjects", headers=admin, json={"code": uuid.uuid4().hex[:8], "name": "Testing"}).json()["id"]
    tid = c.put("/api/tutors/me", headers=tutor, json={"semester": 6, "subject_ids": [sub]}).json()["id"]
    c.patch(f"/api/admin/tutors/{tid}/approve", headers=admin)
    start = datetime.now(timezone.utc) + timedelta(days=1)
    slot = c.post("/api/slots", headers=tutor, json={"start_time": start.isoformat(),
                  "end_time": (start + timedelta(hours=1)).isoformat()}).json()["id"]
    body = {"slot_id": slot, "subject_id": sub}
    first = c.post("/api/bookings", headers=s1, json=body)
    assert first.status_code == 201
    assert c.post("/api/bookings", headers=s2, json=body).status_code == 409
    c.patch(f"/api/bookings/{first.json()['id']}/status", headers=s1, json={"status": "cancelled"})
    assert c.post("/api/bookings", headers=s2, json=body).status_code == 201

    active = c.delete(f"/api/slots/{slot}", headers=tutor)
    assert active.status_code == 409
    mine = c.get("/api/bookings/mine", headers=s2).json()[0]
    c.patch(f"/api/bookings/{mine['id']}/status", headers=s2, json={"status": "cancelled"})
    assert c.delete(f"/api/slots/{slot}", headers=tutor).status_code == 204
    assert c.get("/api/slots", headers=tutor).json() == []
    assert c.get("/api/tutors/me", headers=tutor).status_code == 200

def test_student_cannot_use_admin_api():
    assert c.get("/api/admin/stats", headers=account("student")).status_code == 403
