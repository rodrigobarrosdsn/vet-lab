from fastapi import APIRouter

from .agenda_appointments import router as router_agenda_appointments
from .agenda_settings import router as router_agenda_settings
from .appointments import router as router_appointments
from .auth import router as router_auth
from .auth_activate import router as router_auth_activate
from .auth_password import router as router_auth_password
from .crm_clients import router as router_crm_clients
from .crm_origins import router as router_crm_origins
from .document_templates import router as router_document_templates
from .groups import router as router_groups
from .health import router as router_health
from .mfa import router as router_mfa
from .permissions import router as router_permissions
from .pets import router as router_pets
from .shift_scale import router as router_shift_scale
from .staff import router as router_staff
from .tutors import router as router_tutors
from .visit_types import router as router_visit_types

router = APIRouter()

router.include_router(router_health, tags=["health"])
router.include_router(
    router_appointments, prefix="/appointments", tags=["appointments"]
)
router.include_router(
    router_agenda_appointments, prefix="/v1/appointments", tags=["agenda"]
)
router.include_router(
    router_agenda_settings, prefix="/v1/agenda-settings", tags=["agenda-settings"]
)
router.include_router(
    router_shift_scale, prefix="/v1/shift-scale", tags=["shift-scale"]
)
router.include_router(router_crm_origins, prefix="/v1/crm", tags=["crm"])
router.include_router(router_crm_clients, prefix="/v1/crm", tags=["crm"])
router.include_router(router_auth, prefix="/v1", tags=["auth"])
router.include_router(router_auth_password, prefix="/v1/auth", tags=["auth"])
router.include_router(router_auth_activate, prefix="/v1/auth", tags=["auth"])
router.include_router(
    router_permissions, prefix="/v1/permissions", tags=["permissions"]
)
router.include_router(router_groups, prefix="/v1/groups", tags=["groups"])
router.include_router(router_staff, prefix="/v1/staff", tags=["staff"])
router.include_router(router_tutors, prefix="/v1/tutors", tags=["tutors"])
router.include_router(
    router_visit_types, prefix="/v1/visit-types", tags=["visit-types"]
)
router.include_router(
    router_document_templates,
    prefix="/v1/document-templates",
    tags=["document-templates"],
)
router.include_router(router_pets, prefix="/v1/pets", tags=["pets"])
router.include_router(router_mfa, prefix="/v1/me/mfa", tags=["mfa"])
