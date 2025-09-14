"""
Base model classes for SQLAlchemy ORM.

This module provides the foundational classes and configurations for all database models
in the application. It includes:

1. Naming convention for database constraints
2. Base class with automatic timestamp tracking
3. Consistent string representation for all models

Why use this base class:
- Ensures consistent naming conventions across all database constraints
- Automatically tracks creation and modification timestamps for all records
- Provides readable string representation for debugging and logging
- Reduces boilerplate code in individual model definitions
- Makes database migrations more predictable and manageable
"""

from sqlalchemy import DateTime, MetaData, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

convention = {
    "ix": "index_%(table_name)s_on_%(column_0_name)s",
    "uq": "unique_%(table_name)s_%(column_0_name)s",
    "ck": "check_%(table_name)s_%(constraint_name)s",
    "fk": "foreign_key_%(table_name)s_%(column_0_name)s_references_%(referred_table_name)s",
    "pk": "primary_key_%(table_name)s",
}


class TimestampedBase(DeclarativeBase):
    """
    Base class with automatic timestamp tracking.

    Provides created_at and updated_at fields that are automatically
    managed by the database. All model classes should inherit from this
    base class to ensure consistent timestamp behavior.

    Example usage:
    ```python
    from src.models.base import TimestampedBase
    from sqlalchemy.orm import Mapped, mapped_column
    from sqlalchemy import String

    class User(TimestampedBase):
        __tablename__ = "users"

        id: Mapped[int] = mapped_column(primary_key=True)
        username: Mapped[str] = mapped_column(String(50), unique=True)
        email: Mapped[str] = mapped_column(String(100), unique=True)
    ```
    """

    __abstract__ = True

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime,
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    metadata = MetaData(naming_convention=convention)

    def __repr__(self) -> str:
        columns = ", ".join(
            [
                f"{k}={repr(v)}"
                for k, v in self.__dict__.items()
                if not k.startswith("_")
            ]
        )
        return f"<{self.__class__.__name__}({columns})>"
