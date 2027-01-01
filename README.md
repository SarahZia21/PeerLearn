# PeerLearn

A peer tutoring and session booking platform for university students.

**Author:** Sarah Zia, 63943, BS Software Engineering, Iqra University

## Features
- **Students:** register, search tutors by subject, semester and rating, book and cancel slots, review completed sessions.
- **Tutors:** manage profile and subjects, add and delete slots, accept, reject and complete bookings, view reviews.
- **Admin:** approve tutors, activate or deactivate users, manage subjects, view statistics.

Rules: no overlapping slots, one active booking per slot, one review per completed booking.

## Technology stack
| Layer | Technology |
|---|---|
| Front end | React 18, Vite, React Router, Axios, Tailwind CSS, served by Nginx |
| Back end | FastAPI, Pydantic, Uvicorn |
| ORM and migrations | SQLAlchemy 2, Alembic |
| Database | PostgreSQL (16 with Docker Compose, 18 on Render) |
| Security | JWT, bcrypt, role based access control |
| Deployment | Docker, Docker Compose, Render |

## Architecture
The browser runs the React app, which calls the FastAPI REST API with JSON. Only the API connects to PostgreSQL.

    frontend/          React source, Dockerfile, Nginx config
    backend/app/       routers, services, models, schemas, security (core.py)
    backend/alembic/   database migrations
    backend/tests/     Pytest tests

## Prerequisites
Git and Docker Desktop. To run without Docker: Python 3.12, Node.js 22 and PostgreSQL 16.

## Run with Docker
    git clone https://github.com/SarahZia21/PeerLearn.git
    cd PeerLearn
    docker compose up --build

- App: http://localhost:3000
- API documentation (Swagger): http://localhost:8000/docs
- Local admin: admin@peerlearn.app / ChangeMe123 (for local use only)

## Environment configuration
`.env.example` lists the variables. Docker Compose sets local values itself.

| Variable | Used by | Meaning |
|---|---|---|
| DATABASE_URL | API | PostgreSQL connection string |
| JWT_SECRET | API | Random secret, 32 characters or more |
| ADMIN_EMAIL | API | First admin email (default admin@peerlearn.app) |
| ADMIN_PASSWORD | API | First admin password |
| FRONTEND_URL | API | Front end address allowed by CORS |
| VITE_API_URL | Front end | API address, read at build time |

## Database setup
Create an empty database named `peerlearn`. From `backend/`, run `alembic upgrade head`, then `python -m app.seed` to add the admin and sample subjects. Docker does both automatically.

## Run without Docker
Set DATABASE_URL, JWT_SECRET and ADMIN_PASSWORD in your terminal.

Back end:

    cd backend
    python -m venv venv
    source venv/bin/activate      # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    alembic upgrade head
    python -m app.seed
    uvicorn app.main:app --reload

Front end, in a second terminal (open http://localhost:5173, and set FRONTEND_URL to this address):

    cd frontend
    npm install
    npm run dev

## Tests
The tests write data, so use a separate test database. Set DATABASE_URL to it, then from `backend/`:

    alembic upgrade head
    python -m pytest

## Deployment
In Render choose New, Blueprint, and select this repository (`render.yaml`). Enter a strong ADMIN_PASSWORD when asked. Check that FRONTEND_URL and VITE_API_URL match the addresses Render gives.

**Live URL:** https://peerlearn-web-yrch.onrender.com

**API documentation (Swagger):** https://peerlearn-api-xlhd.onrender.com/docs

The free services sleep when idle, so the first request can take about a minute.


