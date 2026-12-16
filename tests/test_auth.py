
import jwt
from app.database import settings
from datetime import timedelta

from app.core.security import create_access_token
from unittest.mock import MagicMock
from sqlalchemy.exc import IntegrityError


def test_register_user(client):

    response = client.post(
        "/auth/register",
        json={
            "name": "New Customer",
            "email": "newcustomer@test.com",
            "password": "Password123!"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "newcustomer@test.com"
    assert response.json()["role"] == "CUSTOMER"


def test_register_duplicate_email(client, customer_user):

    response = client.post(
        "/auth/register",
        json={
            "name": "Another Customer",
            "email": customer_user.email,
            "password": "Password123!"
        }
    )

    assert response.status_code == 409


def test_login_success(client, customer_user):

    response = client.post(
        "/auth/login",
        json={
            "email": customer_user.email,
            "password": "Customer123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client, customer_user):

    response = client.post(
        "/auth/login",
        json={
            "email": customer_user.email,
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_get_current_user(client, customer_headers, customer_user):

    response = client.get(
        "/auth/me",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == customer_user.id
    assert response.json()["email"] == customer_user.email


def test_get_current_user_without_token(client):

    response = client.get("/auth/me")

    assert response.status_code == 401


def test_admin_endpoint_as_admin(client, admin_headers):

    response = client.get(
        "/auth/admin-test",
        headers=admin_headers
    )

    assert response.status_code == 200


def test_admin_endpoint_as_customer(client, customer_headers):

    response = client.get(
        "/auth/admin-test",
        headers=customer_headers
    )

    assert response.status_code == 403


def test_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer token_invalido"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Token inválido o expirado"


def test_token_without_sub(client):
    token = jwt.encode(
        {},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Token inválido"


def test_token_with_invalid_user_id(client):
    token = create_access_token(99999)

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Usuario no encontrado"


def test_require_role_with_unauthorized_role(
    client, customer_headers
):
    response = client.get(
        "/auth/admin-test",
        headers=customer_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "No tienes permisos para realizar esta operación"
    )


def test_register_user_integrity_error(client, monkeypatch):
    def simulate_integrity_error(self):
        raise IntegrityError(
            "INSERT",
            {},
            Exception("Duplicate email")
        )

    monkeypatch.setattr(
        "sqlalchemy.orm.Session.commit",
        simulate_integrity_error
    )

    response = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "newuser@test.com",
            "password": "Password123!"
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "El email ya está registrado"


def test_create_access_token_with_custom_expiration():
    token = create_access_token(
        user_id=1,
        expires_delta=timedelta(minutes=60)
    )

    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )

    assert payload["sub"] == "1"
    assert "exp" in payload