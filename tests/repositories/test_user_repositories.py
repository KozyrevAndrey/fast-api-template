from unittest.mock import AsyncMock

import pytest

from src.schemas.users import UserCreate, UserUpdate


@pytest.fixture
def fake_session():
    return AsyncMock()


@pytest.mark.asyncio
async def test_get_by_id_existing(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    precreated_user = create_user_template(
        id=1,
        hashed_password=fake("person.password"),
    )
    user = await fake_user_repository(users=[precreated_user]).get_by_id(
        fake_session, precreated_user.id
    )
    assert user.id == precreated_user.id
    assert user.email == precreated_user.email


@pytest.mark.asyncio
async def test_get_by_id_non_existing(
    fake_session,
    fake_user_repository,
    create_user_template,
):
    repo = fake_user_repository()
    user = await repo.get_by_id(fake_session, 999)
    assert user is None


@pytest.mark.asyncio
async def test_get_by_email_existing(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    existing_user = create_user_template(
        id=1,
        email="test@example.com",
        hashed_password=fake("person.password"),
    )
    repo = fake_user_repository(users=[existing_user])
    user = await repo.get_by_email(fake_session, "test@example.com")
    assert user.email == "test@example.com"
    assert user.id == existing_user.id


@pytest.mark.asyncio
async def test_get_by_email_non_existing(
    fake_session,
    fake_user_repository,
):
    repo = fake_user_repository()
    user = await repo.get_by_email(fake_session, "nonexistent@test.com")
    assert user is None


@pytest.mark.asyncio
async def test_get_by_username_existing(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    existing_user = create_user_template(
        id=1,
        username="testuser",
        hashed_password=fake("person.password"),
    )
    repo = fake_user_repository(users=[existing_user])
    user = await repo.get_by_username(fake_session, "testuser")
    assert user.username == "testuser"
    assert user.id == existing_user.id


@pytest.mark.asyncio
async def test_get_by_username_non_existing(
    fake_session,
    fake_user_repository,
):
    repo = fake_user_repository()
    user = await repo.get_by_username(fake_session, "nonexistent")
    assert user is None


@pytest.mark.asyncio
async def test_get_all(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(id=i, hashed_password=fake("person.password"))
        for i in range(1, 4)
    ]
    repo = fake_user_repository(users=users)
    result = await repo.get_all(fake_session)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_all_with_pagination(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(id=i, hashed_password=fake("person.password"))
        for i in range(1, 4)
    ]
    repo = fake_user_repository(users=users)
    result = await repo.get_all(fake_session, skip=1, limit=1)
    assert len(result) == 1


@pytest.mark.asyncio
async def test_create_user(
    fake_session,
    fake_user_repository,
):
    repo = fake_user_repository()
    user_data = UserCreate(
        email="new@test.com", username="newuser", password="password123"
    )
    user = await repo.create(fake_session, obj_in=user_data)

    assert user.email == "new@test.com"
    assert user.username == "newuser"
    assert user.hashed_password == "hashed_password123"
    assert user.is_active is True
    assert user.is_verified is False


@pytest.mark.asyncio
async def test_update_user(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    existing_user = create_user_template(
        id=1,
        first_name="Original",
        hashed_password=fake("person.password"),
    )
    repo = fake_user_repository(users=[existing_user])

    user = await repo.get_by_id(fake_session, 1)
    update_data = UserUpdate(first_name="Updated", is_verified=True)

    updated_user = await repo.update(fake_session, db_obj=user, obj_in=update_data)

    assert updated_user.first_name == "Updated"
    assert updated_user.is_verified is True


@pytest.mark.asyncio
async def test_delete_existing_user(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    existing_user = create_user_template(
        id=1,
        hashed_password=fake("person.password"),
    )
    repo = fake_user_repository(users=[existing_user])

    result = await repo.delete(fake_session, id=1)
    assert result is True

    user = await repo.get_by_id(fake_session, 1)
    assert user is None


@pytest.mark.asyncio
async def test_delete_non_existing_user(
    fake_session,
    fake_user_repository,
):
    repo = fake_user_repository()
    result = await repo.delete(fake_session, id=999)
    assert result is False


@pytest.mark.asyncio
async def test_get_active_users(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(
            id=1, is_active=True, hashed_password=fake("person.password")
        ),
        create_user_template(
            id=2, is_active=True, hashed_password=fake("person.password")
        ),
        create_user_template(
            id=3, is_active=False, hashed_password=fake("person.password")
        ),
    ]
    repo = fake_user_repository(users=users)
    result = await repo.get_active_users(fake_session)
    assert len(result) == 2
    assert all(user.is_active for user in result)


@pytest.mark.asyncio
async def test_get_verified_users(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(
            id=1, is_verified=True, hashed_password=fake("person.password")
        ),
        create_user_template(
            id=2, is_verified=True, hashed_password=fake("person.password")
        ),
        create_user_template(
            id=3, is_verified=False, hashed_password=fake("person.password")
        ),
    ]
    repo = fake_user_repository(users=users)
    result = await repo.get_verified_users(fake_session)
    assert len(result) == 2
    assert all(user.is_verified for user in result)


@pytest.mark.asyncio
async def test_deactivate_user(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    existing_user = create_user_template(
        id=1,
        is_active=True,
        hashed_password=fake("person.password"),
    )
    repo = fake_user_repository(users=[existing_user])

    user = await repo.deactivate_user(fake_session, 1)
    assert user.is_active is False


@pytest.mark.asyncio
async def test_deactivate_non_existing_user(
    fake_session,
    fake_user_repository,
):
    repo = fake_user_repository()
    user = await repo.deactivate_user(fake_session, 999)
    assert user is None


def test_list_users(
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(id=i, hashed_password=fake("person.password"))
        for i in range(1, 4)
    ]
    repo = fake_user_repository(users=users)
    result = repo.list()
    assert len(result) == 3


def test_clear_users(
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(id=i, hashed_password=fake("person.password"))
        for i in range(1, 4)
    ]
    repo = fake_user_repository(users=users)
    repo.clear()
    result = repo.list()
    assert len(result) == 0


@pytest.mark.asyncio
async def test_add_user_directly(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    repo = fake_user_repository()
    new_user = create_user_template(
        id=99,
        email="direct@test.com",
        username="direct",
        hashed_password=fake("person.password"),
    )
    await repo.add(new_user)

    retrieved = await repo.get_by_id(fake_session, 99)
    assert retrieved.email == "direct@test.com"


@pytest.mark.asyncio
async def test_empty_repository(
    fake_session,
    fake_user_repository,
):
    repo = fake_user_repository()

    users = await repo.get_all(fake_session)
    assert len(users) == 0

    user = await repo.get_by_id(fake_session, 1)
    assert user is None


@pytest.mark.asyncio
async def test_custom_user_set(
    fake_session,
    fake_user_repository,
    create_user_template,
    fake,
):
    custom_user = create_user_template(
        id=10,
        email="custom@test.com",
        username="custom",
        hashed_password=fake("person.password"),
        is_active=True,
        is_verified=True,
    )
    repo = fake_user_repository(users=[custom_user])

    user = await repo.get_by_id(fake_session, 10)
    assert user.email == "custom@test.com"

    users = await repo.get_all(fake_session)
    assert len(users) == 1
