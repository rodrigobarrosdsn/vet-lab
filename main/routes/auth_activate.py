from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.tokens import ACTIVATION
from main.db import get_session
from main.routes.auth_password import set_password_with_token
from main.schemas.auth_password import SetPasswordRequestSchema

router = APIRouter()


@router.post("/activate", status_code=status.HTTP_204_NO_CONTENT)
async def activate(
    body: SetPasswordRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> Response:
    staff = await set_password_with_token(session, body, ACTIVATION)
    staff.is_active = True
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
