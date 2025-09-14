import logging
from typing import Annotated, AsyncIterator

from fastapi import Depends
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession as SQLAlchemyAsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.core.settings import Settings

logger = logging.getLogger(__name__)

settings_data = Settings()

async_engine = create_async_engine(
    settings_data.database_url,
    pool_pre_ping=True,
    echo=settings_data.echo_sql,
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=SQLAlchemyAsyncSession,
    autoflush=False,
    expire_on_commit=False,
)


async def get_session() -> AsyncIterator[SQLAlchemyAsyncSession]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except SQLAlchemyError as e:
            logger.exception("Database error occurred: %s", e)
            await session.rollback()
            raise
        finally:
            await session.close()


AsyncSession = Annotated[SQLAlchemyAsyncSession, Depends(get_session)]
