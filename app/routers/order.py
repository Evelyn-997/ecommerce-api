
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse
)
from app.crud import order as order_crud
from app.models.user import User
from app.core.dependencies import get_current_user, require_role


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# CREATE: CUSTOMER Y ADMIN pueden crear pedidos 
@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("CUSTOMER", "ADMIN"))
):

    try:
        return order_crud.create_order(db, order, current_user.id)

    except ValueError as error:
        message = str(error)

        if message == "Usuario no encontrado":
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=400,
            detail=message
        )


# READ: todos los pedidos (solo ADMIN)
# CUSTOMER solamente puede consultar sus pedidos
@router.get("/", response_model=list[OrderResponse])
def read_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("CUSTOMER", "ADMIN"))
):
    if current_user.role == "ADMIN":
        return order_crud.get_orders(db)
    
    return order_crud.get_orders(db, user_id=current_user.id)


# READ: pedido por ID
@router.get("/{order_id}", response_model=OrderResponse)
def read_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("CUSTOMER", "ADMIN"))
):
    order = order_crud.get_order(db, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    # CUSTOMER solamente puede consultar sus pedidos
    if (
        current_user.role != "ADMIN"
        and order.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return order


# UPDATE: estado del pedido (solo ADMIN)
@router.patch("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_data: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN"))
):
    order = order_crud.update_order(
        db,
        order_id,
        order_data
    )

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return order


# DELETE solo ADMIN puede eliminar pedidos pendientes
@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN"))
):
    try:
        order = order_crud.delete_order(db, order_id)

        if order is None:
            raise HTTPException(
                status_code=404,
                detail="Pedido no encontrado"
            )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return None
