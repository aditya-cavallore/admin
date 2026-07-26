from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import api_router
from app.core.config import settings
from app.core.database import close_mongo_connection, connect_to_mongo
from app.services.seed import seed_initial_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    await seed_initial_data()
    yield
    await close_mongo_connection()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Admin dashboard API for developers and data engineers.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "environment": settings.environment}


@app.get("/", tags=["health"])
async def root():
    return {"service": settings.app_name, "docs": "/docs"}
