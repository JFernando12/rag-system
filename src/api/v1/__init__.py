"""API v1 router configuration."""
from fastapi import APIRouter

from .endpoints import chat, conversations, documents, health

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router)
api_router.include_router(documents.router)
api_router.include_router(chat.router)
api_router.include_router(conversations.router)
