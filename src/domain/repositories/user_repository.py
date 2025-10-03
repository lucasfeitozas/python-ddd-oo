from abc import ABC, abstractmethod
from typing import Optional, List

from ..entities.user import User
from ..value_objects.common import Email, CPF


class UserRepository(ABC):
    """Interface do repositório de usuários"""
    
    @abstractmethod
    async def save(self, user: User) -> User:
        """Salva um usuário no repositório"""
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: str) -> Optional[User]:
        """Busca um usuário pelo ID"""
        pass
    
    @abstractmethod
    async def find_by_email(self, email: Email) -> Optional[User]:
        """Busca um usuário pelo email"""
        pass
    
    @abstractmethod
    async def find_by_cpf(self, cpf: CPF) -> Optional[User]:
        """Busca um usuário pelo CPF"""
        pass
    
    @abstractmethod
    async def find_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        """Busca todos os usuários com paginação"""
        pass
    
    @abstractmethod
    async def update(self, user: User) -> User:
        """Atualiza um usuário"""
        pass
    
    @abstractmethod
    async def delete(self, user_id: str) -> bool:
        """Remove um usuário"""
        pass
    
    @abstractmethod
    async def exists_by_email(self, email: Email) -> bool:
        """Verifica se existe um usuário com o email informado"""
        pass
    
    @abstractmethod
    async def exists_by_cpf(self, cpf: CPF) -> bool:
        """Verifica se existe um usuário com o CPF informado"""
        pass
