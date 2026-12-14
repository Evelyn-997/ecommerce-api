
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Datos necesarios para registrar un usuario
class UserRegister(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


# Datos necesarios para iniciar sesión
class UserLogin(BaseModel):

    email: EmailStr
    password: str = Field(
        min_length=1,
        max_length=128
    )


# Respuesta después de iniciar sesión
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Información pública del usuario autenticado
class AuthUserResponse(BaseModel):

    id: int
    name: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)
