import pytest

from app.models.user import User 
from app.core.security import hash_password
from app.crud import user as user_crud
from app.schemas.user import UserCreate, UserUpdate

from sqlalchemy.exc import IntegrityError

def test_get_users_as_admin(client, admin_headers, customer_user):
    response = client.get(
        "/users/",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert len(response.json()) >= 2


def test_get_users_as_customer(client, customer_headers):
    response = client.get(
        "/users/",
        headers=customer_headers
    )

    assert response.status_code == 403


def test_get_own_user(client, customer_headers, customer_user):
    response = client.get(
        f"/users/{customer_user.id}",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert response.json()["email"] == "customer@test.com"


def test_get_other_user_as_customer(
    client, customer_headers, admin_user
):
    response = client.get(
        f"/users/{admin_user.id}",
        headers=customer_headers
    )

    assert response.status_code == 403


def test_get_other_user_as_admin(
    client, admin_headers, customer_user
):
    response = client.get(
        f"/users/{customer_user.id}",
        headers=admin_headers
    )

    assert response.status_code == 200


def test_get_nonexistent_user(client, admin_headers):
    response = client.get(
        "/users/99999",
        headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Usuario no encontrado"


def test_update_own_user(client, customer_headers, customer_user):
    response = client.put(
        f"/users/{customer_user.id}",
        json={"name": "Updated Customer"},
        headers=customer_headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Customer"
    assert response.json()["email"] == "customer@test.com"


def test_update_other_user_as_admin(
    client, admin_headers, customer_user
):
    response = client.put(
        f"/users/{customer_user.id}",
        json={"name": "Updated By Admin"},
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated By Admin"


def test_update_other_user_as_customer(
    client, customer_headers, admin_user
):
    response = client.put(
        f"/users/{admin_user.id}",
        json={"name": "Unauthorized Update"},
        headers=customer_headers
    )

    assert response.status_code == 403


def test_update_nonexistent_user(client, admin_headers):
    response = client.put(
        "/users/99999",
        json={"name": "New Name"},
        headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Usuario no encontrado"


def test_update_user_with_existing_email(
    client, admin_headers, customer_user, admin_user
):
    response = client.put(
        f"/users/{customer_user.id}",
        json={"email": admin_user.email},
        headers=admin_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "El email ya está registrado"


def test_update_user_with_integrity_error(
    client, admin_headers, customer_user, monkeypatch
):
    def simulate_integrity_error(*args, **kwargs):
        raise IntegrityError(
            "UPDATE users",
            {},
            Exception("Error simulado")
        )

    monkeypatch.setattr(
        user_crud,
        "update_user",
        simulate_integrity_error
    )

    response = client.put(
        f"/users/{customer_user.id}",
        json={"name": "Updated Customer"},
        headers=admin_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "No se pudo actualizar el usuario por un conflicto de datos"
    )


def test_update_user_without_token(client, customer_user):
    response = client.put(
        f"/users/{customer_user.id}",
        json={"name": "Updated Customer"}
    )

    assert response.status_code == 401


def test_delete_user_as_admin(
    client, admin_headers, customer_user
):
    response = client.delete(
        f"/users/{customer_user.id}",
        headers=admin_headers
    )

    assert response.status_code == 204

    # Comprobar que el usuario ya no existe
    get_response = client.get(
        f"/users/{customer_user.id}",
        headers=admin_headers
    )

    assert get_response.status_code == 404


def test_delete_user_as_customer(
    client, customer_headers, admin_user
):
    response = client.delete(
        f"/users/{admin_user.id}",
        headers=customer_headers
    )

    assert response.status_code == 403


def test_delete_nonexistent_user(client, admin_headers):
    response = client.delete(
        "/users/99999",
        headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Usuario no encontrado"


def test_create_user_crud(db_session):
    user_data = UserCreate(
        name="New User",
        email="newuser@test.com",
        password="Password123!"
    )

    new_user = user_crud.create_user(db_session, user_data)

    assert new_user.id is not None
    assert new_user.name == "New User"
    assert new_user.email == "newuser@test.com"
    assert new_user.hashed_password != "Password123!"


def test_update_nonexistent_user_crud(db_session):
    user_data = UserUpdate(name="Updated Name")

    result = user_crud.update_user(
        db_session,
        user_id=99999,
        user_data=user_data
    )

    assert result is None


def test_delete_nonexistent_user_crud(db_session):
    result = user_crud.delete_user(
        db_session,
        user_id=99999
    )

    assert result is None


def test_update_user_with_new_email(
    client, customer_headers, customer_user
):
    response = client.put(
        f"/users/{customer_user.id}",
        headers=customer_headers,
        json={
            "email": "newemail@test.com"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "newemail@test.com"