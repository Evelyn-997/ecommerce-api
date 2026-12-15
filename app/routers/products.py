
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)
from app.crud import product as product_crud
from app.models.user import User
from app.core.dependencies import require_role

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# CREATE solamente ADMIN puede crear productos
@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN"))
):

    return product_crud.create_product(db, product)


# READ: todos los productos (CUSTOMER y ADMIN)
@router.get("/", response_model=list[ProductResponse])
def read_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("CUSTOMER","ADMIN"))
):

    return product_crud.get_products(db)


# READ: producto por ID (CUSTOMER y ADMIN)
@router.get("/{product_id}", response_model=ProductResponse)
def read_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("CUSTOMER","ADMIN"))
):

    product = product_crud.get_product(db, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado"
        )

    return product


# UPDATE solamente ADMIN puede actualizar productos
@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN"))
):

    product = product_crud.update_product(
        db,
        product_id,
        product_data
    )

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado"
        )

    return product


# DELETE solamente ADMIN puede eliminar productos
@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN"))
):

    product = product_crud.delete_product(db, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado"
        )

    return None
