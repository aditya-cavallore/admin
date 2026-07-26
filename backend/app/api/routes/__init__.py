from fastapi import APIRouter

from app.api.routes import auth, horses, images, stats, training, users

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(horses.router)
api_router.include_router(images.router)
api_router.include_router(training.router)
api_router.include_router(stats.router)
