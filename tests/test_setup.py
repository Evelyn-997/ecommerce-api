def test_database_connection(db_session):
    assert db_session.is_active


def test_customer_fixture(customer_user):
    assert customer_user.name == "Test Customer"
    assert customer_user.role == "CUSTOMER"


def test_admin_fixture(admin_user):
    assert admin_user.name == "Test Admin"
    assert admin_user.role == "ADMIN"


def test_client_fixture(client):
    assert client is not None


def test_customer_token(customer_token):
    assert isinstance(customer_token, str)
    assert len(customer_token) > 0


def test_admin_token(admin_token):
    assert isinstance(admin_token, str)
    assert len(admin_token) > 0
