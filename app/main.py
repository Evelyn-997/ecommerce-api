from fastapi import FastAPI

from app.database import Base, engine
#from app.models.user import User, Product, Order, OrderItem
from app.routers import users, products, order, auth  

#Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Ecommerce REST API",
    description="REST API for managing users, products and orders",
    version="1.0.0"
)

app.include_router(users.router)
app.include_router(products.router)
app.include_router(order.router)
app.include_router(auth.router)

@app.get("/")
def home():
    return {"message": "Ecommerce API is running"}