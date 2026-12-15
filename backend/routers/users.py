from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db, get_bd
from dependencies.auth_dependencies import get_current_user, require_admin
from models.user_model import User
from schemas.user_schema import UserCreate, UserUpdate, UserUpDate, UserResponse
from services.user_service import(
    get_users as get_users_service,
    get_user_by_id,
    create_user as post_created_service,
    update_user as update_user_service,
    delete_user,
    get_user_by_email,
    get_user_by_document
)

router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.get("/me", response_model=UserResponse)
def read_me(user: User = Depends(get_current_user)):
    return user

@router.get("/admin")
def admin_only(user: User = Depends(require_admin)):
    return {"message": "Bienvenido, admin"}

@router.get("/", response_model=List[UserResponse])
def get_users(
    page: int = 1,
    limit: int =10,
    db: Session = Depends(get_bd),
    user: User = Depends(require_admin)
):
    return get_users_service(db, page, limit)

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int, 
    db:Session = Depends(get_bd),
    user: User = Depends(require_admin)
    ):
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    return db_user

@router.post("/", response_model= UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    new_user:UserCreate, 
    db:Session = Depends(get_bd),
    user: User = Depends(require_admin)
):
    if get_user_by_email(db, new_user.email):
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="El correo ya se encentra registrado"
        )

    if new_user.document_number and get_user_by_document(db, new_user.document_number):
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="El número de documento ya se encuentra registrado"
        )
    return post_created_service(db, new_user.model_dump())

@router.put("/", response_model=UserResponse)
def update_user(
    data_user: UserUpDate, 
    db:Session = Depends(get_bd),
    user: User = Depends(require_admin)
    ):
    resp = update_user_service(db, data_user.model_dump(exclude_unset=True))
    if not resp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado o ID invalido"
        )
    return resp

@router.delete("/{user_id}")
def delete_existing_user(
    user_id: int, 
    db:Session = Depends(get_bd),
    user: User = Depends(require_admin)
    ) :
    if not delete_user(db, user_id) :
        raise HTTPException (
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    return {"message": "Usuario eliminado correctamente"}