import pytest
from app.crud import order as order_crud
from app.schemas.order import OrderCreate, OrderItemCreate
from app.models.products import Product
from app.models.orders import Order

# --------------------------------------------------
# FIXTURES
# --------------------------------------------------

@pytest.fixture
def order_product(client, admin_headers):

    response = client.post(
        "/products/",
        headers=admin_headers,
        json={
            "name": "Order Test Product",
            "description": "Product for order tests",
            "price": 25.00,
            "stock": 10
        }
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def customer_order(client, customer_headers, order_product):

    response = client.post(
        "/orders/",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": order_product["id"],
                    "quantity": 2
                }
            ]
        }
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def admin_order(client, admin_headers, order_product):

    response = client.post(
        "/orders/",
        headers=admin_headers,
        json={
            "items": [
                {
                    "product_id": order_product["id"],
                    "quantity": 1
                }
            ]
        }
    )

    assert response.status_code == 201
    return response.json()


# --------------------------------------------------
# CREATE ORDER
# --------------------------------------------------

def test_create_order(client, customer_headers, order_product):

    response = client.post(
        "/orders/",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": order_product["id"],
                    "quantity": 2
                }
            ]
        }
    )

    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"
    assert response.json()["total"] == "50.00"
    assert len(response.json()["items"]) == 1


def test_create_order_decreases_stock(
    client, customer_headers, admin_headers, order_product
):

    response = client.post(
        "/orders/",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": order_product["id"],
                    "quantity": 3
                }
            ]
        }
    )

    assert response.status_code == 201

    product_response = client.get(
        f"/products/{order_product['id']}",
        headers=admin_headers
    )

    assert product_response.status_code == 200
    assert product_response.json()["stock"] == 7


def test_create_order_with_insufficient_stock(
    client, customer_headers, admin_headers, order_product
):

    response = client.post(
        "/orders/",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": order_product["id"],
                    "quantity": 20
                }
            ]
        }
    )

    assert response.status_code == 400

    product_response = client.get(
        f"/products/{order_product['id']}",
        headers=admin_headers
    )

    assert product_response.json()["stock"] == 10


def test_create_order_with_nonexistent_product(
    client, customer_headers
):

    response = client.post(
        "/orders/",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": 99999,
                    "quantity": 1
                }
            ]
        }
    )

    assert response.status_code == 400


def test_create_order_with_invalid_quantity(
    client, customer_headers, order_product
):

    response = client.post(
        "/orders/",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": order_product["id"],
                    "quantity": 0
                }
            ]
        }
    )

    assert response.status_code == 422


def test_create_order_without_token(client, order_product):

    response = client.post(
        "/orders/",
        json={
            "items": [
                {
                    "product_id": order_product["id"],
                    "quantity": 1
                }
            ]
        }
    )

    assert response.status_code == 401


# --------------------------------------------------
# GET ORDERS
# --------------------------------------------------

def test_customer_get_own_orders(
    client, customer_headers, customer_order
):

    response = client.get(
        "/orders/",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == customer_order["id"]


def test_admin_get_all_orders(
    client, admin_headers, customer_order, admin_order
):

    response = client.get(
        "/orders/",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_customer_cannot_get_another_users_order(
    client, customer_headers, admin_order
):

    response = client.get(
        f"/orders/{admin_order['id']}",
        headers=customer_headers
    )

    assert response.status_code == 404


def test_admin_can_get_another_users_order(
    client, admin_headers, customer_order
):

    response = client.get(
        f"/orders/{customer_order['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == customer_order["id"]


def test_get_nonexistent_order(client, admin_headers):

    response = client.get(
        "/orders/99999",
        headers=admin_headers
    )

    assert response.status_code == 404


# --------------------------------------------------
# UPDATE ORDER
# --------------------------------------------------

def test_update_order_as_admin(
    client, admin_headers, customer_order
):

    response = client.patch(
        f"/orders/{customer_order['id']}",
        headers=admin_headers,
        json={
            "status": "PROCESSING"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "PROCESSING"


def test_customer_cannot_update_order(
    client, customer_headers, customer_order
):

    response = client.patch(
        f"/orders/{customer_order['id']}",
        headers=customer_headers,
        json={
            "status": "PROCESSING"
        }
    )

    assert response.status_code == 403


def test_update_nonexistent_order(client, admin_headers):

    response = client.patch(
        "/orders/99999",
        headers=admin_headers,
        json={
            "status": "PROCESSING"
        }
    )

    assert response.status_code == 404


# --------------------------------------------------
# DELETE ORDER
# --------------------------------------------------

def test_delete_pending_order_and_restore_stock(
    client, admin_headers, customer_order, order_product
):

    response = client.delete(
        f"/orders/{customer_order['id']}",
        headers=admin_headers
    )

    assert response.status_code == 204

    product_response = client.get(
        f"/products/{order_product['id']}",
        headers=admin_headers
    )

    assert product_response.json()["stock"] == 10


def test_customer_cannot_delete_order(
    client, customer_headers, customer_order
):

    response = client.delete(
        f"/orders/{customer_order['id']}",
        headers=customer_headers
    )

    assert response.status_code == 403


def test_cannot_delete_non_pending_order(
    client, admin_headers, customer_order, order_product
):

    update_response = client.patch(
        f"/orders/{customer_order['id']}",
        headers=admin_headers,
        json={
            "status": "PROCESSING"
        }
    )

    assert update_response.status_code == 200

    delete_response = client.delete(
        f"/orders/{customer_order['id']}",
        headers=admin_headers
    )

    assert delete_response.status_code == 400

    product_response = client.get(
        f"/products/{order_product['id']}",
        headers=admin_headers
    )

    # El stock no debe restaurarse si el pedido no se puede eliminar
    assert product_response.json()["stock"] == 8


def test_delete_nonexistent_order(client, admin_headers):

    response = client.delete(
        "/orders/99999",
        headers=admin_headers
    )

    assert response.status_code == 404

# --------------------------------------------------
# CRUD EDGE CASES
# --------------------------------------------------

def test_create_order_with_nonexistent_user(db_session):

    order_data = OrderCreate(
        items=[
            OrderItemCreate(
                product_id=1,
                quantity=1
            )
        ]
    )

    with pytest.raises(ValueError, match="Usuario no encontrado"):
        order_crud.create_order(
            db_session,
            order_data,
            user_id=99999
        )


def test_delete_order_rollback_on_database_error(
    db_session,
    customer_order,
    monkeypatch
):

    def simulate_database_error():
        raise RuntimeError("Error simulado de base de datos")

    monkeypatch.setattr(
        db_session,
        "commit",
        simulate_database_error
    )

    with pytest.raises(
        RuntimeError,
        match="Error simulado de base de datos"
    ):
        order_crud.delete_order(
            db_session,
            customer_order["id"]
        )

def test_create_order_user_not_found(
    client, admin_headers, monkeypatch
):
    def simulate_user_not_found(*args, **kwargs):
        raise ValueError("Usuario no encontrado")

    monkeypatch.setattr(
        order_crud,
        "create_order",
        simulate_user_not_found
    )

    response = client.post(
        "/orders/",
        json={
            "items": [
                {
                    "product_id": 1,
                    "quantity": 1
                }
            ]
        },
        headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Usuario no encontrado"


def test_order_create_with_unique_products():
    order_data = OrderCreate(
        items=[
            OrderItemCreate(product_id=1, quantity=2),
            OrderItemCreate(product_id=2, quantity=1)
        ]
    )

    assert len(order_data.items) == 2
    assert order_data.items[0].product_id == 1
    assert order_data.items[1].product_id == 2


def test_order_create_with_duplicate_products():
    with pytest.raises(
        ValueError,
        match="No puedes incluir el mismo producto dos veces"
    ):
        OrderCreate(
            items=[
                OrderItemCreate(product_id=1, quantity=2),
                OrderItemCreate(product_id=1, quantity=1)
            ]
        )


def test_delete_order_when_product_not_found(
    db_session, customer_order, monkeypatch
):
    original_query = db_session.query

    class EmptyProductQuery:
        def filter(self, *args, **kwargs):
            return self

        def with_for_update(self):
            return self

        def first(self):
            return None

    def mock_query(model):
        if model is Product:
            return EmptyProductQuery()

        return original_query(model)

    monkeypatch.setattr(db_session, "query", mock_query)

    order_crud.delete_order(
        db_session,
        customer_order["id"]
    )

    # El pedido debe haberse eliminado igualmente.
    remaining_order = original_query(Order).filter(
        Order.id == customer_order["id"]
    ).first()

    assert remaining_order is None