from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import AsyncSessionLocal
from src.repositories.users import user_repository
from src.services.users import UserService


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_user_service() -> UserService:
    return UserService(repository=user_repository)
