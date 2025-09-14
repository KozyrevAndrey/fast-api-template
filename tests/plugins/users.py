import datetime
import random
from dataclasses import dataclass
from typing import Any

import pytest

from src.schemas.users import UserBase, UserCreate


@dataclass
class UserTemplate:
    id: int
    email: str
    username: str
    first_name: str
    last_name: str
    is_active: bool = True
    is_verified: bool = False
    is_admin: bool = False
    created_at: datetime.datetime | None = None
    updated_at: datetime.datetime | None = None
    hashed_password: str | None = None


@dataclass
class NewUserTemplate(UserTemplate):
    password: str = None


@pytest.fixture()
def create_user(fake):
    def _factory(**kwargs: Any) -> UserBase:
        defaults = {
            "email": fake("person.email"),
            "username": fake("person.username"),
            "first_name": fake("person.first_name"),
            "last_name": fake("person.last_name"),
            "is_active": random.choice([True, False]),
            "is_verified": random.choice([True, False]),
            "is_admin": random.choice([True, False]),
        }
        defaults.update(kwargs)
        return UserBase(**defaults)

    return _factory


@pytest.fixture()
def create_user_template(fake):
    def _factory(id=None, **kwargs) -> UserTemplate:
        defaults = {
            "id": id or random.randint(1, 10000),
            "email": fake("person.email"),
            "username": fake("person.username"),
            "first_name": fake("person.first_name"),
            "last_name": fake("person.last_name"),
            "is_active": random.choice([True, False]),
            "is_verified": random.choice([True, False]),
            "is_admin": random.choice([True, False]),
            "created_at": datetime.datetime.now(),
            "updated_at": datetime.datetime.now(),
        }
        defaults.update(kwargs)
        return UserTemplate(**defaults)

    return _factory


@pytest.fixture()
def create_user_create(fake):
    def _factory(**kwargs: Any) -> UserCreate | NewUserTemplate:
        defaults = {
            "email": fake("person.email"),
            "username": fake("person.username"),
            "first_name": fake("person.first_name"),
            "last_name": fake("person.last_name"),
            "password": fake("person.password"),
            "is_active": random.choice([True, False]),
            "is_verified": random.choice([True, False]),
            "is_admin": random.choice([True, False]),
        }
        defaults.update(kwargs)
        return UserCreate(**defaults)

    return _factory
