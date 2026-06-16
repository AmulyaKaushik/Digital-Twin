from fastapi import APIRouter

from app.api.v1.routers import conversations, documents, health, twins

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(twins.router, prefix="/twins", tags=["twins"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
