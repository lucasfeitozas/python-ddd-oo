from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import timedelta
from sqlalchemy.orm import Session

from .auth import AuthService, get_auth_service, get_current_active_user, ACCESS_TOKEN_EXPIRE_MINUTES
from ...application.use_cases.user_use_cases import UserUseCases
from ...application.dto.user_dto import (
    CreateUserDTO, UpdateUserDTO, UserResponseDTO, 
    LoginDTO, ChangePasswordDTO, TokenResponseDTO
)
from ...domain.entities.user import User
from ...infrastructure.database.connection import get_db
from ...infrastructure.repositories.sqlalchemy_user_repository import SQLAlchemyUserRepository
from ...domain.services.user_service import UserDomainService
from ...domain.services.event_log_service import EventLogDomainService
from ...infrastructure.repositories.sqlalchemy_event_log_repository import SQLAlchemyEventLogRepository

router = APIRouter(prefix="/users", tags=["users"])


def get_user_use_cases(db: Session = Depends(get_db)) -> UserUseCases:
    """Factory para os use cases de usuário"""
    user_repository = SQLAlchemyUserRepository(db)
    user_service = UserDomainService(user_repository)
    eventlog_repository = SQLAlchemyEventLogRepository(db)
    eventlog_service = EventLogDomainService(eventlog_repository)
    return UserUseCases(user_repository, user_service, eventlog_service)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: CreateUserDTO,
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Registra um novo usuário"""
    try:
        return await user_use_cases.create_user(user_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponseDTO)
async def login(
    login_data: LoginDTO,
    user_use_cases: UserUseCases = Depends(get_user_use_cases),
    auth_service: AuthService = Depends(get_auth_service)
) -> TokenResponseDTO:
    """Faz login de um usuário"""
    user = await user_use_cases.authenticate_user(login_data)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth_service.create_access_token(
        data={"sub": user.id}, expires_delta=access_token_expires
    )
    
    return TokenResponseDTO(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.get("/me", response_model=UserResponseDTO)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
) -> UserResponseDTO:
    """Obtém o perfil do usuário atual"""
    user_dto = await user_use_cases.get_user_by_id(current_user.id)
    if not user_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user_dto


@router.put("/me", response_model=UserResponseDTO)
async def update_current_user_profile(
    user_data: UpdateUserDTO,
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
) -> UserResponseDTO:
    """Atualiza o perfil do usuário atual"""
    try:
        updated_user = await user_use_cases.update_user(current_user.id, user_data)
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return updated_user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/change-password")
async def change_password(
    password_data: ChangePasswordDTO,
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Altera a senha do usuário atual"""
    try:
        success = await user_use_cases.change_password(current_user.id, password_data)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to change password"
            )
        return {"message": "Password changed successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{user_id}", response_model=UserResponseDTO)
async def get_user_by_id(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
) -> UserResponseDTO:
    """Obtém um usuário pelo ID"""
    user_dto = await user_use_cases.get_user_by_id(user_id)
    if not user_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user_dto


@router.get("/", response_model=List[UserResponseDTO])
async def list_users(
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
) -> List[UserResponseDTO]:
    """Lista usuários com paginação"""
    return await user_use_cases.list_users(limit=limit, offset=offset)


@router.post("/{user_id}/activate", response_model=UserResponseDTO)
async def activate_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
) -> UserResponseDTO:
    """Ativa um usuário"""
    updated_user = await user_use_cases.activate_user(user_id)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return updated_user


@router.post("/{user_id}/deactivate", response_model=UserResponseDTO)
async def deactivate_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
) -> UserResponseDTO:
    """Desativa um usuário"""
    updated_user = await user_use_cases.deactivate_user(user_id)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return updated_user


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Remove um usuário"""
    success = await user_use_cases.delete_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return {"message": "User deleted successfully"}
