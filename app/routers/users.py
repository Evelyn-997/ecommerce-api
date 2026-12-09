from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.crud import user as user_crud
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])

# CREATE
@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )
    
    return user_crud.create_user(db, user)

# READ: obtener todos los usuarios
@router.get("/", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return user_crud.get_users(db)

# READ: obtener un usuario por ID
@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):

    user = user_crud.get_user(db, user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

#UPDATE: actualizar un usuario
@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_data : UserUpdate, db: Session = Depends(get_db)):

    user = user_crud.get_user(db, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return user_crud.update_user(db, user_id, user_data)

#DELETE: eliminar un usuario
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):

    user = user_crud.get_user(db, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    user_crud.delete_user(db, user_id)
    return None