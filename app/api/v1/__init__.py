from fastapi import APIRouter

from app.api.v1.expenses import router as expenses_router
from app.api.v1.health import router as health_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router, tags=["health"])
api_v1_router.include_router(expenses_router, tags=["expenses"])
