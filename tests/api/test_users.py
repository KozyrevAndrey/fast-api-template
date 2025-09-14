from src.core.dependencies import get_user_service
from src.services.users import UserService


# GET /users/ Tests
def test_get_users_empty(
    dynamic_client,
    fake_user_repository,
):
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(),
        service=UserService,
    ) as client:
        response = client.get("/users/")
        assert response.status_code == 200
        assert response.json() == []


def test_get_users_with_data(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(id=i, hashed_password=fake("person.password"))
        for i in range(1, 4)
    ]
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=users),
        service=UserService,
    ) as client:
        response = client.get("/users/")
        assert response.status_code == 200
        assert len(response.json()) == 3


def test_get_users_with_pagination(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(id=i, hashed_password=fake("person.password"))
        for i in range(1, 6)
    ]
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=users),
        service=UserService,
    ) as client:
        response = client.get("/users/?skip=2&limit=2")
        assert response.status_code == 200
        assert len(response.json()) == 2


# GET /users/{user_id} Tests
def test_get_user_existing(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    fake,
):
    user = create_user_template(id=1, hashed_password=fake("person.password"))
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=[user]),
        service=UserService,
    ) as client:
        response = client.get("/users/1")
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["id"] == 1
        assert response_data["email"] == user.email


def test_get_user_not_found(
    dynamic_client,
    fake_user_repository,
):
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(),
        service=UserService,
    ) as client:
        response = client.get("/users/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"


# POST /users/ Tests
def test_create_user_success(
    dynamic_client,
    fake_user_repository,
    create_user_create,
):
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(),
        service=UserService,
    ) as client:
        user_data = create_user_create()
        response = client.post("/users/", json=user_data.model_dump())
        assert response.status_code == 201
        response_data = response.json()
        assert response_data["email"] == user_data.email
        assert response_data["username"] == user_data.username
        assert "password" not in response_data
        assert "hashed_password" not in response_data


def test_create_user_email_already_exists(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    create_user_create,
    fake,
):
    existing_user = create_user_template(
        id=1,
        email="test@example.com",
        hashed_password=fake("person.password"),
    )
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=[existing_user]),
        service=UserService,
    ) as client:
        user_data = create_user_create(email="test@example.com")
        response = client.post("/users/", json=user_data.model_dump())
        assert response.status_code == 400
        assert response.json()["detail"] == "Email already registered"


def test_create_user_username_already_exists(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    create_user_create,
    fake,
):
    existing_user = create_user_template(
        id=1,
        username="testuser",
        hashed_password=fake("person.password"),
    )
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=[existing_user]),
        service=UserService,
    ) as client:
        user_data = create_user_create(username="testuser")
        response = client.post("/users/", json=user_data.model_dump())
        assert response.status_code == 400
        assert response.json()["detail"] == "Username already taken"


def test_create_user_invalid_data(
    dynamic_client,
    fake_user_repository,
):
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(),
        service=UserService,
    ) as client:
        response = client.post(
            "/users/",
            json={"email": "invalid-email", "username": "", "password": "123"},
        )
        assert response.status_code == 422


# PUT /users/{user_id} Tests
def test_update_user_success(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    fake,
):
    user = create_user_template(
        id=1,
        first_name="Original",
        hashed_password=fake("person.password"),
    )
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=[user]),
        service=UserService,
    ) as client:
        update_data = {"first_name": "Updated", "is_verified": True}
        response = client.put("/users/1", json=update_data)
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["first_name"] == "Updated"
        assert response_data["is_verified"] is True


def test_update_user_not_found(
    dynamic_client,
    fake_user_repository,
):
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(),
        service=UserService,
    ) as client:
        response = client.put("/users/999", json={"first_name": "Updated"})
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"


# DELETE /users/{user_id} Tests
def test_delete_user_success(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    fake,
):
    user = create_user_template(id=1, hashed_password=fake("person.password"))
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=[user]),
        service=UserService,
    ) as client:
        response = client.delete("/users/1")
        assert response.status_code == 204
        assert response.content == b""


def test_delete_user_not_found(
    dynamic_client,
    fake_user_repository,
):
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(),
        service=UserService,
    ) as client:
        response = client.delete("/users/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"


# GET /users/active/ Tests
def test_get_active_users(
    dynamic_client,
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
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=users),
        service=UserService,
    ) as client:
        response = client.get("/users/active/")
        assert response.status_code == 200
        response_data = response.json()
        assert len(response_data) == 2
        assert all(user["is_active"] for user in response_data)


def test_get_active_users_empty(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    fake,
):
    users = [
        create_user_template(
            id=1, is_active=False, hashed_password=fake("person.password")
        ),
        create_user_template(
            id=2, is_active=False, hashed_password=fake("person.password")
        ),
    ]
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=users),
        service=UserService,
    ) as client:
        response = client.get("/users/active/")
        assert response.status_code == 200
        assert response.json() == []


# PATCH /users/{user_id}/deactivate Tests
def test_deactivate_user_success(
    dynamic_client,
    fake_user_repository,
    create_user_template,
    fake,
):
    user = create_user_template(
        id=1,
        is_active=True,
        hashed_password=fake("person.password"),
    )
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(users=[user]),
        service=UserService,
    ) as client:
        response = client.patch("/users/1/deactivate")
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["is_active"] is False


def test_deactivate_user_not_found(
    dynamic_client,
    fake_user_repository,
):
    with dynamic_client(
        dependency=get_user_service,
        repository=fake_user_repository(),
        service=UserService,
    ) as client:
        response = client.patch("/users/999/deactivate")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"
