
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.user import User
from app.models.products import Product
from app.models.orders import Order
from app.models.order_items import OrderItem

from app.schemas.order import OrderCreate, OrderUpdate


# CREATE
def create_order(db: Session, order_data: OrderCreate, user_id: int):

    try:
        # Comprobar que existe el usuario
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if user is None:
            raise ValueError("Usuario no encontrado")

        # Obtener y bloquear los productos durante la transacción
        product_ids = [item.product_id for item in order_data.items]

        products = db.query(Product).filter(
            Product.id.in_(product_ids)
        ).with_for_update().all()

        products_by_id = {product.id: product for product in products}

        if len(products_by_id) != len(product_ids):
            raise ValueError("Uno o varios productos no existen")

        total = Decimal("0.00")
        order_items = []

        # Comprobar stock y calcular importe
        for item in order_data.items:

            product = products_by_id[item.product_id]

            if product.stock < item.quantity:
                raise ValueError(
                    f"Stock insuficiente para el producto: {product.name}"
                )

            product.stock -= item.quantity

            total += product.price * item.quantity

            order_items.append(
                OrderItem(
                    product_id=product.id,
                    quantity=item.quantity,
                    unit_price=product.price
                )
            )

        # Crear el pedido
        new_order = Order(
            user_id=user.id,
            status="PENDING",
            total=total,
            items=order_items
        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        return new_order

    except Exception:
        db.rollback()
        raise


# READ: obtener todos los pedidos
def get_orders(db: Session, user_id: int | None = None):
    query = db.query(Order)
    if user_id is not None:
        query = query.filter(Order.user_id == user_id)
    return query.order_by(Order.id).all()


# READ: obtener un pedido por ID
def get_order(db: Session, order_id: int):
    return db.query(Order).filter(
        Order.id == order_id
    ).first()


# UPDATE: actualizar el estado
def update_order(
    db: Session,
    order_id: int,
    order_data: OrderUpdate
):
    order = get_order(db, order_id)

    if order is None:
        return None

    order.status = order_data.status

    db.commit()
    db.refresh(order)

    return order


# DELETE
def delete_order(db: Session, order_id: int):
    order = get_order(db, order_id)

    if order is None:
        return None

    if order.status != "PENDING":
        raise ValueError(
            "Solo se pueden eliminar pedidos pendientes"
        )

    try:
        # Recuperar el stock de los productos
        for item in order.items:

            product = db.query(Product).filter(
                Product.id == item.product_id
            ).with_for_update().first()

            if product is not None:
                product.stock += item.quantity

        db.delete(order)
        db.commit()

        return order

    except Exception:
        db.rollback()
        raise
