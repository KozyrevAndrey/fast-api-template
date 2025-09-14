from typing import Sequence

from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.users import User
from src.schemas.users import UserCreate, UserUpdate
from src.repositories.base import RepositoryProtocol


class UserService:
    def __init__(self, repository: RepositoryProtocol[User, UserCreate, UserUpdate]):
        self.repository = repository
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def hash_password(self, password: str) -> str:
        return self.pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return self.pwd_context.verify(plain_password, hashed_password)

    async def get_all(
        self, session: AsyncSession, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        return await self.repository.get_all(session, skip=skip, limit=limit)

    async def get_by_id(self, session: AsyncSession, user_id: int) -> User | None:
        return await self.repository.get_by_id(session, user_id)

    async def get_by_email(self, session: AsyncSession, email: str) -> User | None:
        # Check if repository has this method (UserRepository does)
        if hasattr(self.repository, 'get_by_email'):
            return await self.repository.get_by_email(session, email)
        raise NotImplementedError("Repository doesn't support get_by_email")

    async def get_by_username(self, session: AsyncSession, username: str) -> User | None:
        # Check if repository has this method (UserRepository does)
        if hasattr(self.repository, 'get_by_username'):
            return await self.repository.get_by_username(session, username)
        raise NotImplementedError("Repository doesn't support get_by_username")

    async def create(self, session: AsyncSession, user_data: UserCreate) -> User:
        # Hash password and create user manually since we need special handling
        user = User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=self.hash_password(user_data.password),
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            is_active=user_data.is_active,
            is_verified=user_data.is_verified,
            is_admin=user_data.is_admin,
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user

    async def update(
        self, session: AsyncSession, user_id: int, user_data: UserUpdate
    ) -> User | None:
        user = await self.repository.get_by_id(session, user_id)
        if not user:
            return None

        return await self.repository.update(session, db_obj=user, obj_in=user_data)

    async def delete(self, session: AsyncSession, user_id: int) -> bool:
        return await self.repository.delete(session, id=user_id)

    async def get_active_users(
        self, session: AsyncSession, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        # Check if repository has this method (UserRepository does)
        if hasattr(self.repository, 'get_active_users'):
            return await self.repository.get_active_users(session, skip=skip, limit=limit)
        raise NotImplementedError("Repository doesn't support get_active_users")

    async def deactivate_user(self, session: AsyncSession, user_id: int) -> User | None:
        # Check if repository has this method (UserRepository does)
        if hasattr(self.repository, 'deactivate_user'):
            return await self.repository.deactivate_user(session, user_id)
        raise NotImplementedError("Repository doesn't support deactivate_user")
