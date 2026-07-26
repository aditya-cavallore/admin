# 🐎 EquineOps Admin Dashboard

An admin dashboard for **developers and data engineers** managing an equine
leg-health monitoring platform. Each user manages multiple horses; every horse
is photographed daily — **4 legs × morning & evening = 8 leg images per horse
per day** — and has a training log.

- **Frontend:** React (Vite) + React Router + Recharts
- **Backend:** FastAPI (async) with JWT auth and role-based access control
- **Database:** MongoDB (via Motor)

## Features

- 🔐 JWT authentication with roles (`admin`, `developer`, `data_engineer`, `viewer`)
- 🐎 **Horses** registry — breed, discipline, status (active / injured / resting / retired), tags
- 🦵 **Leg images** gallery — filter by horse, date, session (AM/PM), leg, and review state; mark images reviewed
- 🏇 **Training sessions** — daily training log per horse (activity, duration, intensity)
- 📊 **Dashboard** — daily capture coverage vs. expected (8/horse/day), images-by-leg, horse status, latest captures
- ♻️ Cascade delete + denormalized horse names kept in sync

## Project layout

```
backend/    FastAPI app (app/), tests, Dockerfile
frontend/   React app (src/), Vite, Dockerfile + nginx
docker-compose.yml   MongoDB + backend + frontend
```

## Quick start (Docker)

```bash
docker compose up --build
```

- Frontend → http://localhost:5173
- Backend API docs → http://localhost:8000/docs
- Default seeded login → `admin@example.com` / `admin123`

## Local development

### Backend

```bash
cd backend
pip install -r requirements.txt          # or: pip install -e ".[dev]"
cp .env.example .env                      # point MONGODB_URI at your Mongo
uvicorn app.main:app --reload
```

Requires a running MongoDB (`mongodb://localhost:27017` by default). On first
start the app seeds an admin user plus sample horses, training sessions, and a
few days of leg images.

Run tests (no MongoDB needed — uses an in-memory mock):

```bash
cd backend && pip install -e ".[dev]" && pytest
```

### Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, proxies /api to :8000
```

## Data model

| Collection          | Key fields |
|---------------------|-----------|
| `users`             | email, role, hashed_password, is_active |
| `horses`            | name, breed, sex, birth_year, owner, barn, discipline, status, tags |
| `leg_images`        | horse_id, captured_date, session (morning/evening), leg (FL/FR/HL/HR), image_url, reviewed |
| `training_sessions` | horse_id, date, activity, duration_min, intensity, trainer |

## API overview

| Method | Path | Notes |
|--------|------|-------|
| POST | `/api/auth/login` | email + password → JWT |
| GET | `/api/stats/overview` | dashboard KPIs |
| GET | `/api/stats/daily-coverage` | per-day capture counts vs expected |
| GET/POST/PATCH/DELETE | `/api/horses` | horse registry (cascade delete) |
| GET/POST/PATCH/DELETE | `/api/leg-images` | filter by horse/date/session/leg/reviewed |
| GET/POST/PATCH/DELETE | `/api/training-sessions` | training log |
| GET/POST/PATCH/DELETE | `/api/users` | admin only for writes |

> ⚠️ Change `SECRET_KEY` and the default superuser password before deploying.
