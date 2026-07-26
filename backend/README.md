# EquineOps Admin — Backend

FastAPI + MongoDB (Motor) backend for the equine leg-health monitoring dashboard.

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

- Interactive docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## Tests

```bash
pip install -e ".[dev]"
pytest
```

Tests use `mongomock-motor`, so no MongoDB instance is required.

## Structure

```
app/
  core/       config, database, security
  models/     pydantic schemas (user, horse, leg_image, training)
  api/
    deps.py   auth dependencies + RBAC
    routes/   auth, users, horses, images, training, stats
  services/   startup data seeding
```
