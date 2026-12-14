
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse
)
from app.crud import order as order_crud


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# CREATE
@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db)
):

    try:
        return order_crud.create_order(db, order)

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


# READ: todos los pedidos
@router.get("/", response_model=list[OrderResponse])
def read_orders(db: Session = Depends(get_db)):
    return order_crud.get_orders(db)


# READ: pedido por ID
@router.get("/{order_id}", response_model=OrderResponse)
def read_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = order_crud.get_order(db, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return order


# UPDATE: estado del pedido
@router.patch("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_data: OrderUpdate,
    db: Session = Depends(get_db)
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


# DELETE
@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = order_crud.delete_order(db, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return None
