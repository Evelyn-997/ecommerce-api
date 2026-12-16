import pytest

# --------------------------------------------------
# PRODUCT FIXTURE
# --------------------------------------------------

@pytest.fixture
def product(client, admin_headers):

    response = client.post(
        "/products/",
        headers=admin_headers,
        json={
            "name": "Test Product",
            "description": "Product created for testing",
            "price": 29.99,
            "stock": 50
        }
    )

    assert response.status_code == 201

    return response.json()

# --------------------------------------------------
# CREATE PRODUCT
# --------------------------------------------------

def test_create_product(client, admin_headers):

    response = client.post(
        "/products/",
        headers=admin_headers,
        json={
            "name": "Keyboard",
            "description": "Mechanical keyboard",
            "price": 59.99,
            "stock": 20
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Keyboard"
    assert float(response.json()["price"]) == 59.99
    assert response.json()["stock"] == 20


def test_create_product_as_customer(client, customer_headers):

    response = client.post(
        "/products/",
        headers=customer_headers,
        json={
            "name": "Mouse",
            "description": "Wireless mouse",
            "price": 19.99,
            "stock": 10
        }
    )

    assert response.status_code == 403


def test_create_product_without_token(client):

    response = client.post(
        "/products/",
        json={
            "name": "Monitor",
            "description": "Full HD monitor",
            "price": 149.99,
            "stock": 5
        }
    )

    assert response.status_code == 401

# --------------------------------------------------
# GET PRODUCTS
# --------------------------------------------------

def test_get_products(client, admin_headers, product):

    response = client.get(
        "/products/",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Test Product"


def test_get_product_by_id(client, customer_headers, product):

    response = client.get(
        f"/products/{product['id']}",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == product["id"]
    assert response.json()["name"] == "Test Product"


def test_get_nonexistent_product(client, admin_headers):

    response = client.get(
        "/products/99999",
        headers=admin_headers
    )

    assert response.status_code == 404

# --------------------------------------------------
# UPDATE PRODUCT
# --------------------------------------------------

def test_update_product(client, admin_headers, product):

    response = client.patch(
        f"/products/{product['id']}",
        headers=admin_headers,
        json={
            "name": "Updated Product",
            "price": 39.99,
            "stock": 30
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Product"
    assert float(response.json()["price"]) == 39.99
    assert response.json()["stock"] == 30


def test_update_product_as_customer(client, customer_headers, product):

    response = client.patch(
        f"/products/{product['id']}",
        headers=customer_headers,
        json={
            "name": "Unauthorized Update"
        }
    )

    assert response.status_code == 403


def test_update_nonexistent_product(client, admin_headers):

    response = client.patch(
        "/products/99999",
        headers=admin_headers,
        json={
            "name": "Nonexistent Product"
        }
    )

    assert response.status_code == 404

# --------------------------------------------------
# DELETE PRODUCT
# --------------------------------------------------

def test_delete_product(client, admin_headers, product):

    response = client.delete(
        f"/products/{product['id']}",
        headers=admin_headers
    )

    assert response.status_code == 204

    # Comprobar que el producto ya no existe
    get_response = client.get(
        f"/products/{product['id']}",
        headers=admin_headers
    )

    assert get_response.status_code == 404


def test_delete_product_as_customer(client, customer_headers, product):

    response = client.delete(
        f"/products/{product['id']}",
        headers=customer_headers
    )

    assert response.status_code == 403


def test_delete_nonexistent_product(client, admin_headers):

    response = client.delete(
        "/products/99999",
        headers=admin_headers
    )

    assert response.status_code == 404

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

def test_create_product_with_invalid_price(client, admin_headers):

    response = client.post(
        "/products/",
        headers=admin_headers,
        json={
            "name": "Invalid Product",
            "description": "Product with invalid price",
            "price": 0,
            "stock": 10
        }
    )

    assert response.status_code == 422


def test_create_product_with_negative_stock(client, admin_headers):

    response = client.post(
        "/products/",
        headers=admin_headers,
        json={
            "name": "Invalid Product",
            "description": "Product with negative stock",
            "price": 10.99,
            "stock": -5
        }
    )

    assert response.status_code == 422
