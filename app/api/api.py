from fastapi import APIRouter
from app.api.endpoints import auth , bookmark , search

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(bookmark.router, prefix="/bookmark", tags=["bookmarks"])
api_router.include_router(search.router, prefix="/search", tags=["search"])