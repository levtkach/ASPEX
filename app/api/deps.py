from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.messages import MSG_INVALID_TOKEN, MSG_UNAUTHORIZED, MSG_USER_NOT_FOUND
from app.core.security import decode_access_token
from app.models import User
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    session: AsyncSession = Depends(get_session),
):
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=MSG_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Bearer"},
        )
    uid = decode_access_token(credentials.credentials)
    if not uid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=MSG_INVALID_TOKEN,
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = await UserRepository(session).get_by_id(uid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=MSG_USER_NOT_FOUND,
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_auth_service(session: AsyncSession = Depends(get_session)):
    return AuthService(session)
