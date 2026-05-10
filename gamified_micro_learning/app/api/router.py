from fastapi import APIRouter
from app.api.endpoints import content, gamification

api_router = APIRouter()

api_router.include_router(content.router, prefix="/microlearning", tags=["content"])
api_router.include_router(gamification.router, prefix="/microlearning", tags=["gamification"])
