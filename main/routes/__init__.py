from fastapi import APIRouter

from .appointments import router as router_appointments
from .health import router as router_health

router = APIRouter()

router.include_router(router_health, tags=["health"])
router.include_router(
    router_appointments, prefix="/appointments", tags=["appointments"]
)
