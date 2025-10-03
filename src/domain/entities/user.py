from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum

from .base import BaseEntity
from ..value_objects.common import Email, CPF, Phone, Address


class UserStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


@dataclass
class User(BaseEntity):
    """Entidade Usuário representando um usuário do sistema"""
    name: str
    email: Email 
    cpf: CPF
    phone: Phone
    address: Address
    password_hash: str
    status: UserStatus = UserStatus.ACTIVE
    last_login: Optional[datetime] = None
    
    def __post_init__(self):
        super().__init__()
        if not self.name or not self.name.strip():
            raise ValueError("Nome não pode ser vazio")
        
        if len(self.name.strip()) < 2:
            raise ValueError("Nome deve ter pelo menos 2 caracteres")
        
        if not self.password_hash:
            raise ValueError("Hash da senha não pode ser vazio")
    
    def __eq__(self, other) -> bool:
        """Override do dataclass para usar a igualdade da BaseEntity baseada no ID"""
        return BaseEntity.__eq__(self, other)
    
    def __hash__(self) -> int:
        """Override do dataclass para usar o hash da BaseEntity baseado no ID"""
        return BaseEntity.__hash__(self)
    
    def activate(self) -> None:
        """Ativa o usuário"""
        self.status = UserStatus.ACTIVE
        self.updated_at = datetime.utcnow()
    
    def deactivate(self) -> None:
        """Desativa o usuário"""
        self.status = UserStatus.INACTIVE
        self.updated_at = datetime.utcnow()
    
    def suspend(self) -> None:
        """Suspende o usuário"""
        self.status = UserStatus.SUSPENDED
        self.updated_at = datetime.utcnow()
    
    def update_last_login(self) -> None:
        """Atualiza o último login do usuário"""
        self.last_login = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def update_profile(self, name: Optional[str] = None, phone: Optional[Phone] = None, 
                      address: Optional[Address] = None) -> None:
        """Atualiza o perfil do usuário"""
        if name and name.strip():
            if len(name.strip()) < 2:
                raise ValueError("Nome deve ter pelo menos 2 caracteres")
            self.name = name.strip()
        
        if phone:
            self.phone = phone
        
        if address:
            self.address = address
        
        self.updated_at = datetime.utcnow()
    
    def is_active(self) -> bool:
        """Verifica se o usuário está ativo"""
        return self.status == UserStatus.ACTIVE
    
    def can_login(self) -> bool:
        """Verifica se o usuário pode fazer login"""
        return self.status in [UserStatus.ACTIVE]
