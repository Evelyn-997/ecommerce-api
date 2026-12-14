
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


# Producto incluido en el pedido
class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


# Datos para crear un pedido
class OrderCreate(BaseModel):
    user_id: int = Field(gt=0)
    items: list[OrderItemCreate] = Field(min_length=1)

    @model_validator(mode="after")
    def check_duplicate_products(self):
        product_ids = [item.product_id for item in self.items]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError("No puedes incluir el mismo producto dos veces")

        return self


# Datos para actualizar el estado
class OrderUpdate(BaseModel):
    status: Literal[
        "PENDING",
        "PROCESSING",
        "SHIPPED",
        "DELIVERED"
    ]


# Detalle de un pedido
class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)


# Respuesta de un pedido
class OrderResponse(BaseModel):
    id: int
    user_id: int
    status: str
    total: Decimal
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)

 