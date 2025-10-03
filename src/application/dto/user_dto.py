from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime


@dataclass
class CreateUserDTO:
    """DTO para criação de usuário"""
    name: str
    email: str
    cpf: str
    phone: str
    street: str
    number: str
    complement: str
    neighborhood: str
    city: str
    state: str
    zip_code: str
    password: str


@dataclass
class UpdateUserDTO:
    """DTO para atualização de usuário"""
    name: Optional[str] = None
    phone: Optional[str] = None
    street: Optional[str] = None
    number: Optional[str] = None
    complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None


@dataclass
class UserResponseDTO:
    """DTO de resposta para usuário"""
    id: str
    name: str
    email: str
    cpf: str
    phone: str
    street: str
    number: str
    complement: str
    neighborhood: str
    city: str
    state: str
    zip_code: str
    status: str
    last_login: Optional[datetime]
    created_at: datetime
    updated_at: datetime


@dataclass
class LoginDTO:
    """DTO para login"""
    email: str
    password: str


@dataclass
class ChangePasswordDTO:
    """DTO para alteração de senha"""
    current_password: str
    new_password: str


@dataclass
class TokenResponseDTO:
    """DTO de resposta do token de autenticação"""
    access_token: str
    token_type: str
    expires_in: int
