from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.users import User
from src.repositories.base import BaseRepository, RepositoryProtocol
from src.schemas.users import UserCreate, UserUpdate


class UserRepository(RepositoryProtocol[User, UserCreate, UserUpdate]):

    def __init__(self, base_repo: BaseRepository[User, UserCreate, UserUpdate] | None = None):
        self._base_repo = base_repo or BaseRepository(User)

    async def get_by_id(self, session: AsyncSession, id: int) -> User | None:
        return await self._base_repo.get_by_id(session, id)

    async def get_all(
        self, session: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        return await self._base_repo.get_all(session, skip=skip, limit=limit)

    async def create(
        self, session: AsyncSession, *, obj_in: UserCreate
    ) -> User:
        return await self._base_repo.create(session, obj_in=obj_in)

    async def update(
        self, session: AsyncSession, *, db_obj: User, obj_in: UserUpdate
    ) -> User:
        return await self._base_repo.update(session, db_obj=db_obj, obj_in=obj_in)

    async def delete(self, session: AsyncSession, *, id: int) -> bool:
        return await self._base_repo.delete(session, id=id)

    async def get_by_email(self, session: AsyncSession, email: str) -> User | None:
        result = await session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_username(
        self, session: AsyncSession, username: str
    ) -> User | None:
        result = await session.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def get_active_users(
        self, session: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        result = await session.execute(
            select(User).where(User.is_active).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def get_verified_users(
        self, session: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        result = await session.execute(
            select(User).where(User.is_verified).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def deactivate_user(self, session: AsyncSession, user_id: int) -> User | None:
        user = await self.get_by_id(session, user_id)
        if user is None:
            return None

        user.is_active = False
        await session.commit()
        await session.refresh(user)
        return user


# Instance to be used throughout the application
user_repository: RepositoryProtocol[User, UserCreate, UserUpdate] = UserRepository()
