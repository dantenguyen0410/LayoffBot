from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_v1_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.schemas.expense import HealthResponse

logger = configure_logging(settings.log_level)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Zero-authentication personal expense tracking API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["health"])
def root_health() -> HealthResponse:
    return HealthResponse(status="ok")


app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
