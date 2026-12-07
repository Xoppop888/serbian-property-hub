from fastapi import APIRouter

from app.admin.router import router as admin_router
from app.api.v1.auth import router as auth_router
from app.api.v1.favorites import router as favorites_router
from app.api.v1.locations import router as locations_router
from app.api.v1.properties import router as properties_router
from app.api.v1.saved_searches import router as saved_searches_router
from app.api.v1.sources import router as sources_router
from app.api.v1.users import router as users_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(auth_router)
api_v1_router.include_router(users_router)
api_v1_router.include_router(locations_router)
api_v1_router.include_router(sources_router)
api_v1_router.include_router(properties_router)
api_v1_router.include_router(favorites_router)
api_v1_router.include_router(saved_searches_router)
api_v1_router.include_router(admin_router)
