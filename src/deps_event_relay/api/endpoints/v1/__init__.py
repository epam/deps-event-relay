from fastapi import APIRouter

from .events import events_router

__all__ = ["v1_router"]

v1_router = APIRouter(prefix="/v1")
v1_router.include_router(events_router)
