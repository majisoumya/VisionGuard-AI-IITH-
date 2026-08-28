from fastapi import APIRouter
from app.api.v1.health import router as health_router
from app.api.v1.analyses import router as analyses_router
from app.api.v1.analyze import router as analyze_router

api_v1_router = APIRouter()

# Include sub-routers
api_v1_router.include_router(health_router)
api_v1_router.include_router(analyses_router)
api_v1_router.include_router(analyze_router)
