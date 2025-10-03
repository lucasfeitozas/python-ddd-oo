from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
import json

from ...domain.entities.user import User, UserStatus
from ...domain.repositories.user_repository import UserRepository
from ...domain.value_objects.common import Email, CPF, Phone, Address
from ..database.models import UserModel


class SQLAlchemyUserRepository(UserRepository):
    """Implementação do repositório de usuários usando SQLAlchemy"""
    
    def __init__(self, session: Session):
        self.session = session
    
    async def save(self, user: User) -> User:
        """Salva um usuário no repositório"""
        user_model = UserModel(
            id=user.id,
            name=user.name,
            email=user.email.value,
            cpf=user.cpf.value,
            phone=user.phone.value,
            street=user.address.street,
            number=user.address.number,
            complement=user.address.complement,
            neighborhood=user.address.neighborhood,
            city=user.address.city,
            state=user.address.state,
            zip_code=user.address.zip_code,
            password_hash=user.password_hash,
            status=user.status.value,
            last_login=user.last_login,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        
        self.session.add(user_model)
        self.session.commit()
        self.session.refresh(user_model)
        
        return self._model_to_entity(user_model)
    
    async def find_by_id(self, user_id: str) -> Optional[User]:
        """Busca um usuário pelo ID"""
        user_model = self.session.query(UserModel).filter(UserModel.id == user_id).first()
        return self._model_to_entity(user_model) if user_model else None
    
    async def find_by_email(self, email: Email) -> Optional[User]:
        """Busca um usuário pelo email"""
        user_model = self.session.query(UserModel).filter(UserModel.email == email.value).first()
        return self._model_to_entity(user_model) if user_model else None
    
    async def find_by_cpf(self, cpf: CPF) -> Optional[User]:
        """Busca um usuário pelo CPF"""
        user_model = self.session.query(UserModel).filter(UserModel.cpf == cpf.value).first()
        return self._model_to_entity(user_model) if user_model else None
    
    async def find_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        """Busca todos os usuários com paginação"""
        user_models = (self.session.query(UserModel)
                      .offset(offset)
                      .limit(limit)
                      .all())
        
        return [self._model_to_entity(model) for model in user_models]
    
    async def update(self, user: User) -> User:
        """Atualiza um usuário"""
        user_model = self.session.query(UserModel).filter(UserModel.id == user.id).first()
        if not user_model:
            raise ValueError("Usuário não encontrado")
        
        user_model.name = user.name
        user_model.email = user.email.value
        user_model.cpf = user.cpf.value
        user_model.phone = user.phone.value
        user_model.street = user.address.street
        user_model.number = user.address.number
        user_model.complement = user.address.complement
        user_model.neighborhood = user.address.neighborhood
        user_model.city = user.address.city
        user_model.state = user.address.state
        user_model.zip_code = user.address.zip_code
        user_model.password_hash = user.password_hash
        user_model.status = user.status.value
        user_model.last_login = user.last_login
        user_model.updated_at = user.updated_at
        
        self.session.commit()
        self.session.refresh(user_model)
        
        return self._model_to_entity(user_model)
    
    async def delete(self, user_id: str) -> bool:
        """Remove um usuário"""
        user_model = self.session.query(UserModel).filter(UserModel.id == user_id).first()
        if not user_model:
            return False
        
        self.session.delete(user_model)
        self.session.commit()
        return True
    
    async def exists_by_email(self, email: Email) -> bool:
        """Verifica se existe um usuário com o email informado"""
        return self.session.query(UserModel).filter(UserModel.email == email.value).first() is not None
    
    async def exists_by_cpf(self, cpf: CPF) -> bool:
        """Verifica se existe um usuário com o CPF informado"""
        return self.session.query(UserModel).filter(UserModel.cpf == cpf.value).first() is not None
    
    def _model_to_entity(self, model: UserModel) -> User:
        """Converte um modelo SQLAlchemy para entidade do domínio"""
        address = Address(
            street=model.street,
            number=model.number,
            complement=model.complement or "",
            neighborhood=model.neighborhood,
            city=model.city,
            state=model.state,
            zip_code=model.zip_code
        )
        
        user = User(
            name=model.name,
            email=Email(model.email),
            cpf=CPF(model.cpf),
            phone=Phone(model.phone),
            address=address,
            password_hash=model.password_hash,
            status=UserStatus(model.status),
            last_login=model.last_login
        )
        
        # Definir atributos da BaseEntity manualmente
        user.id = model.id
        user.created_at = model.created_at
        user.updated_at = model.updated_at
        
        return user
