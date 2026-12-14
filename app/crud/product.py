
from sqlalchemy.orm import Session

from app.models.products import Product
from app.schemas.product import ProductCreate, ProductUpdate


# CREATE
def create_product(db: Session, product_data: ProductCreate):

    new_product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        stock=product_data.stock
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


# READ: obtener todos los productos
def get_products(db: Session):

    return db.query(Product).order_by(Product.id).all()


# READ: obtener un producto por ID
def get_product(db: Session, product_id: int):

    return db.query(Product).filter(
        Product.id == product_id
    ).first()


# UPDATE
def update_product(
    db: Session,
    product_id: int,
    product_data: ProductUpdate):

    product = get_product(db, product_id)

    if product is None:
        return None

    update_data = product_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)

    return product


# DELETE
def delete_product(db: Session, product_id: int):

    product = get_product(db, product_id)

    if product is None:
        return None

    db.delete(product)
    db.commit()

    return product
