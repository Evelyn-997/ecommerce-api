from pydantic import BaseModel, EmailStr, ConfigDict, Field

#datos necesarios para crear un usuario
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100) 
    email: EmailStr
    password: str = Field(min_length=8)

#Datos que se puede modificar 
class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = Field(default=None)

# Datos que devuelve la API al crear un usuario
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)