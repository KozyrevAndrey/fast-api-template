"""
Mock implementations of repositories for testing.

This module provides mock versions of repositories that can be used
in tests to avoid database interactions and control return values.
"""

from typing import Callable, Generator, Sequence

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.users import User
from src.schemas.users import UserCreate, UserUpdate


class FakeUserRepository:
    def __init__(self, users: list[User | UserCreate] | None = None):
        self._users = users or []
        self._counter = max((u.id for u in self._users), default=0) + 1

    async def add(self, user: User) -> User:
        self._users.append(user)
        if user.id >= self._counter:
            self._counter = user.id + 1
        return user

    async def get_by_id(self, session: AsyncSession, id: int) -> User | None:
        print(self._users)
        return next((u for u in self._users if u.id == id), None)

    async def get_by_email(self, session: AsyncSession, email: str) -> User | None:
        return next((u for u in self._users if u.email == email), None)

    async def get_by_username(
        self, session: AsyncSession, username: str
    ) -> User | None:
        return next((u for u in self._users if u.username == username), None)

    async def get_all(
        self, session: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        return self._users[skip : skip + limit]

    async def create(self, session: AsyncSession, *, obj_in: UserCreate) -> User:
        user = User(
            id=self._counter,
            email=obj_in.email,
            username=obj_in.username,
            hashed_password="hashed_" + obj_in.password,
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            is_active=obj_in.is_active if hasattr(obj_in, "is_active") else True,
            is_verified=obj_in.is_verified if hasattr(obj_in, "is_verified") else False,
            is_admin=obj_in.is_admin if hasattr(obj_in, "is_admin") else False,
        )
        self._users.append(user)
        self._counter += 1
        return user

    async def update(
        self, session: AsyncSession, *, db_obj: User, obj_in: UserUpdate
    ) -> User:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        return db_obj

    async def delete(self, session: AsyncSession, *, id: int) -> bool:
        user = next((u for u in self._users if u.id == id), None)
        if user:
            self._users.remove(user)
            return True
        return False

    async def get_active_users(
        self, session: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        active_users = [u for u in self._users if u.is_active]
        return active_users[skip : skip + limit]

    async def get_verified_users(
        self, session: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> Sequence[User]:
        verified_users = [u for u in self._users if u.is_verified]
        return verified_users[skip : skip + limit]

    async def deactivate_user(self, session: AsyncSession, user_id: int) -> User | None:
        user = next((u for u in self._users if u.id == user_id), None)
        if user:
            user.is_active = False
            return user
        return None

    def list(self) -> list[User]:
        return list(self._users)

    def clear(self) -> None:
        self._users.clear()
        self._counter = 1


@pytest.fixture
def fake_user_repository() -> Generator[
    Callable[[list[User] | None], FakeUserRepository], None, None
]:
    repositories: list[FakeUserRepository] = []

    def _factory(users: list[User] | None = None) -> FakeUserRepository:
        repo = FakeUserRepository(users)
        repositories.append(repo)
        return repo

    yield _factory

    for repo in repositories:
        repo.clear()
