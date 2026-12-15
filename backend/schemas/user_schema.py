from pydantic import BaseModel, EmailStr
from typing import Optional

class UserBase(BaseModel):
    names: Optional[str] = None
    surnames: Optional[str] = None
    document_type: Optional[str] = None
    document_number: Optional[str] = None
    email: EmailStr
    role: str = "guest"
    disabled: bool = False

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    id: Optional[int] = None
    names: Optional[str] = None
    surnames: Optional[str] = None
    document_type: Optional[str] = None
    document_number: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    disabled: Optional[bool] = None
    password: Optional[str] = None

# Alias de compatibilidad
UserUpDate = UserUpdate

class UserResponse(UserBase):
    id: int
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str