from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, SecurityScopes

from main.auth.security import ACCESS, decode_token


class Scopes:
    """Day-1 permission catalog names, seeded in db/init/004_staff_rbac_seed.sql."""

    PERMISSION_READ = "permission:read"
    ROLE_MANAGE = "role:manage"
    STAFF_MANAGE = "staff:manage"
    STAFF_READ = "staff:read"
    TUTOR_READ = "tutor:read"
    TUTOR_MANAGE = "tutor:manage"
    PET_READ = "pet:read"
    PET_MANAGE = "pet:manage"
    APPOINTMENT_READ = "appointment:read"
    APPOINTMENT_MANAGE = "appointment:manage"
    CRM_READ = "crm:read"
    CRM_MANAGE = "crm:manage"
    DOCUMENT_MANAGE = "document:manage"


@dataclass(frozen=True)
class CurrentStaff:
    id: int
    tenant_id: int
    scopes: frozenset[str]


_bearer = HTTPBearer(auto_error=False)

_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Not authenticated",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_current_staff(
    security_scopes: SecurityScopes,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> CurrentStaff:
    """Caller of a valid access JWT holding every scope the route asks for."""
    if credentials is None:
        raise _UNAUTHORIZED
    try:
        claims = decode_token(credentials.credentials, ACCESS)
        staff = CurrentStaff(
            id=int(claims["sub"]),
            tenant_id=int(claims["tenant_id"]),
            scopes=frozenset(claims["scopes"]),
        )
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise _UNAUTHORIZED from None
    if not set(security_scopes.scopes) <= staff.scopes:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return staff


def require_scopes(*scopes: str) -> CurrentStaff:
    """`staff: CurrentStaff = require_scopes(Scopes.X)` - all listed scopes needed."""
    return Security(get_current_staff, scopes=list(scopes))


def require_any_scope(*scopes: str) -> CurrentStaff:
    """Like require_scopes, but one of the listed scopes is enough."""

    async def dependency(
        staff: CurrentStaff = Security(get_current_staff),
    ) -> CurrentStaff:
        if not staff.scopes & set(scopes):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden"
            )
        return staff

    return Depends(dependency)
