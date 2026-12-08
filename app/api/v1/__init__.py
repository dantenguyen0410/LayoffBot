from fastapi import APIRouter

from app.api.v1.expenses import router as expenses_router
from app.api.v1.health import router as health_router
from app.api.v1.recurring_bills import router as recurring_bills_router
from app.api.v1.savings_goals import router as savings_goals_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(expenses_router)
api_v1_router.include_router(recurring_bills_router)
api_v1_router.include_router(savings_goals_router)
