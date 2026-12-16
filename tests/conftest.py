import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.main import app
from app.database import Base, settings, get_db
from app.models.user import User
from app.core.security import hash_password, create_access_token

# Importar los modelos para registrarlos en Base.metadata
from app.models import user, products, orders, order_items


# --------------------------------------------------
# DATABASE ENGINE
# --------------------------------------------------

@pytest.fixture(scope="session")
def test_engine():

    database_url = settings.TEST_DATABASE_URL

    # Protección: impedir que los tests utilicen la BD de desarrollo
    database_name = make_url(database_url).database

    if database_name != "ecommerce_test_db":
        raise RuntimeError(
            "La base de datos configurada no es ecommerce_test_db"
        )

    engine = create_engine(database_url)

    # Preparar las tablas de la base de datos de pruebas
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    yield engine

    # Eliminar las tablas al finalizar la ejecución de Pytest
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# --------------------------------------------------
# DATABASE SESSION
# --------------------------------------------------

@pytest.fixture
def db_session(test_engine):

    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )

    yield session

    session.close()
    transaction.rollback()
    connection.close()


# --------------------------------------------------
# FASTAPI TEST CLIENT
# --------------------------------------------------

@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# --------------------------------------------------
# TEST USERS
# --------------------------------------------------

@pytest.fixture
def customer_user(db_session):

    user = User(
        name="Test Customer",
        email="customer@test.com",
        hashed_password=hash_password("Customer123!"),
        role="CUSTOMER"
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def admin_user(db_session):

    user = User(
        name="Test Admin",
        email="admin@test.com",
        hashed_password=hash_password("Admin123!"),
        role="ADMIN"
    )

    db_session.add(user)
    db_session.flush()

    return user


# --------------------------------------------------
# JWT TOKENS
# --------------------------------------------------

@pytest.fixture
def customer_token(customer_user):

    return create_access_token(customer_user.id)


@pytest.fixture
def admin_token(admin_user):

    return create_access_token(admin_user.id)


# --------------------------------------------------
# AUTHORIZATION HEADERS
# --------------------------------------------------

@pytest.fixture
def customer_headers(customer_token):

    return {
        "Authorization": f"Bearer {customer_token}"
    }


@pytest.fixture
def admin_headers(admin_token):

    return {
        "Authorization": f"Bearer {admin_token}"
    }
