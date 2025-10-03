import os
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from ...domain.entities.user import User
from ...domain.repositories.user_repository import UserRepository
from ...domain.value_objects.common import Email
from ...infrastructure.database.connection import get_db

# Configurações JWT
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# Configurações de segurança
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """Serviço de autenticação e autorização"""
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """Cria um token de acesso JWT"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    async def get_current_user(self, credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
        """Obtém o usuário atual a partir do token JWT"""
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
        try:
            payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: str = payload.get("sub")
            if user_id is None:
                raise credentials_exception
        except JWTError:
            raise credentials_exception
        
        user = await self.user_repository.find_by_id(user_id)
        if user is None:
            raise credentials_exception
        
        if not user.can_login():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is inactive"
            )
        
        return user


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Factory para o serviço de autenticação"""
    from ...infrastructure.repositories.sqlalchemy_user_repository import SQLAlchemyUserRepository
    user_repository = SQLAlchemyUserRepository(db)
    return AuthService(user_repository)


async def get_current_user(auth_service: AuthService = Depends(get_auth_service), credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Obtém o usuário atual a partir do token JWT"""
    return await auth_service.get_current_user(credentials)


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Obtém o usuário atual ativo"""
    if not current_user.is_active():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user
