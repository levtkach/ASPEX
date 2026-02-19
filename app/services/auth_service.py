from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.messages import MSG_BAD_CREDENTIALS, MSG_EMAIL_EXISTS
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest


class AuthService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._user_repo = UserRepository(session)

    async def register(self, body: RegisterRequest):
        if await self._user_repo.get_by_email(body.email):
            raise HTTPException(status.HTTP_409_CONFLICT, detail=MSG_EMAIL_EXISTS)
        user = User(
            email=body.email,
            hashed_password=hash_password(body.password),
            phone_number=body.phone_number,
            full_name=body.full_name,
        )
        user = await self._user_repo.add(user)
        return user, create_access_token(user.id)

    async def login(self, body: LoginRequest):
        user = await self._user_repo.get_by_email(body.email)
        if not user or not verify_password(body.password, user.hashed_password):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail=MSG_BAD_CREDENTIALS)
        return user, create_access_token(user.id)

    async def get_user_by_id(self, user_id: str):
        return await self._user_repo.get_by_id(user_id)
