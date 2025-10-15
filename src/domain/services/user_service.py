from typing import Optional
from passlib.context import CryptContext

from ..entities.user import User
from ..repositories.user_repository import UserRepository
from ..value_objects.common import Email, CPF, Phone, Address


class UserDomainService:
    """Serviço de domínio para operações relacionadas a usuários"""
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
        # Usa PBKDF2-SHA256 para evitar limitações do bcrypt e garantir compatibilidade
        self.pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
    
    async def create_user(self, name: str, email: Email, cpf: CPF, phone: Phone,
                         address: Address, password: str) -> User:
        """Cria um novo usuário"""
        # Verifica se já existe um usuário com o mesmo email
        existing_user_email = await self.user_repository.find_by_email(email)
        if existing_user_email:
            raise ValueError("Já existe um usuário com este email")
        
        # Verifica se já existe um usuário com o mesmo CPF
        existing_user_cpf = await self.user_repository.find_by_cpf(cpf)
        if existing_user_cpf:
            raise ValueError("Já existe um usuário com este CPF")
        
        # Valida a senha
        if not password or len(password) < 8:
            raise ValueError("Senha deve ter pelo menos 8 caracteres")
        
        # Cria hash da senha
        password_hash = self.pwd_context.hash(password)
        
        # Cria o usuário
        user = User(
            name=name,
            email=email,
            cpf=cpf,
            phone=phone,
            address=address,
            password_hash=password_hash
        )
        
        return await self.user_repository.save(user)
    
    async def authenticate_user(self, email: Email, password: str) -> Optional[User]:
        """Autentica um usuário"""
        user = await self.user_repository.find_by_email(email)
        if not user:
            return None
        
        if not user.can_login():
            return None
        
        if not self.pwd_context.verify(password, user.password_hash):
            return None
        
        # Atualiza o último login
        user.update_last_login()
        await self.user_repository.update(user)
        
        return user
    
    async def change_password(self, user_id: str, current_password: str, new_password: str) -> bool:
        """Altera a senha de um usuário"""
        user = await self.user_repository.find_by_id(user_id)
        if not user:
            raise ValueError("Usuário não encontrado")
        
        # Verifica a senha atual
        if not self.pwd_context.verify(current_password, user.password_hash):
            raise ValueError("Senha atual incorreta")
        
        # Valida a nova senha
        if not new_password or len(new_password) < 8:
            raise ValueError("Nova senha deve ter pelo menos 8 caracteres")
        
        # Atualiza a senha
        user.password_hash = self.pwd_context.hash(new_password)
        await self.user_repository.update(user)
        
        return True
    
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verifica se uma senha está correta"""
        return self.pwd_context.verify(password, hashed_password)
    
    def hash_password(self, password: str) -> str:
        """Gera hash de uma senha"""
        return self.pwd_context.hash(password)
