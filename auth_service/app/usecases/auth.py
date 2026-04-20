from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InvalidCredentialsError, UserAlreadyExistsError, UserNotFoundError
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse, UserRegisterRequest


class AuthUseCase:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def register_user(self, data: UserRegisterRequest) -> User:
        existing_user = await self.users.get_by_email(data.email)
        if existing_user:
            raise UserAlreadyExistsError()

        user = await self.users.create(
            email=data.email,
            password_hash=hash_password(data.password),
            role="user",
        )
        await self.session.commit()
        return user

    async def login(self, *, email: str, password: str) -> TokenResponse:
        user = await self.users.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()

        access_token = create_access_token(sub=str(user.id), role=user.role)
        return TokenResponse(access_token=access_token)

    async def get_user_by_id(self, user_id: int) -> User:
        user = await self.users.get_by_id(user_id)
        if not user:
            raise UserNotFoundError()
        return user
