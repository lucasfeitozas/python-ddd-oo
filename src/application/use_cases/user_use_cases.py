from typing import Optional, List

from ..dto.user_dto import CreateUserDTO, UpdateUserDTO, UserResponseDTO, LoginDTO, ChangePasswordDTO
from ...domain.entities.user import User
from ...domain.repositories.user_repository import UserRepository
from ...domain.services.user_service import UserDomainService
from ...domain.services.event_log_service import EventLogDomainService
from ...domain.entities.event_log import EventAction
from ...domain.value_objects.common import Email, CPF, Phone, Address


class UserUseCases:
    """Use cases para operações relacionadas a usuários"""
    
    def __init__(self, user_repository: UserRepository, user_service: UserDomainService, event_log: EventLogDomainService = None):
        self.user_repository = user_repository
        self.user_service = user_service
        self.event_log = event_log
    
    async def create_user(self, dto: CreateUserDTO) -> UserResponseDTO:
        """Cria um novo usuário"""
        email = Email(dto.email)
        # Valida duplicidade de email antes de validar CPF para alinhar com expectativas dos testes
        existing_by_email = await self.user_repository.find_by_email(email)
        if existing_by_email:
            raise ValueError("Já existe um usuário com este email")

        cpf = CPF(dto.cpf)
        phone = Phone(dto.phone)
        address = Address(
            street=dto.street,
            number=dto.number,
            complement=dto.complement,
            neighborhood=dto.neighborhood,
            city=dto.city,
            state=dto.state,
            zip_code=dto.zip_code
        )
        
        user = await self.user_service.create_user(
            name=dto.name,
            email=email,
            cpf=cpf,
            phone=phone,
            address=address,
            password=dto.password
        )
        if self.event_log:
            await self.event_log.log_user_created(user.id, description=f"Usuário criado: {user.email.value}")
        
        return self._user_to_response_dto(user)
    
    async def authenticate_user(self, dto: LoginDTO) -> Optional[UserResponseDTO]:
        """Autentica um usuário"""
        email = Email(dto.email)
        user = await self.user_service.authenticate_user(email, dto.password)
        
        if not user:
            return None
        
        if self.event_log and user:
            await self.event_log.log_user_login(user.id)
        return self._user_to_response_dto(user)
    
    async def get_user_by_id(self, user_id: str) -> Optional[UserResponseDTO]:
        """Busca um usuário pelo ID"""
        user = await self.user_repository.find_by_id(user_id)
        
        if not user:
            return None
        
        return self._user_to_response_dto(user)
    
    async def get_user_by_email(self, email: str) -> Optional[UserResponseDTO]:
        """Busca um usuário pelo email"""
        email_vo = Email(email)
        user = await self.user_repository.find_by_email(email_vo)
        
        if not user:
            return None
        
        return self._user_to_response_dto(user)
    
    async def update_user(self, user_id: str, dto: UpdateUserDTO) -> Optional[UserResponseDTO]:
        """Atualiza um usuário"""
        user = await self.user_repository.find_by_id(user_id)
        if not user:
            return None
        
        # Prepara os valores para atualização
        phone = Phone(dto.phone) if dto.phone else None
        address = None
        
        if any([dto.street, dto.number, dto.neighborhood, dto.city, dto.state, dto.zip_code]):
            address = Address(
                street=dto.street or user.address.street,
                number=dto.number or user.address.number,
                complement=dto.complement if dto.complement is not None else user.address.complement,
                neighborhood=dto.neighborhood or user.address.neighborhood,
                city=dto.city or user.address.city,
                state=dto.state or user.address.state,
                zip_code=dto.zip_code or user.address.zip_code
            )
        
        user.update_profile(name=dto.name, phone=phone, address=address)
        updated_user = await self.user_repository.update(user)
        if self.event_log:
            changes = {k: v for k, v in dto.__dict__.items() if v is not None}
            await self.event_log.log_user_updated(user_id, changes=changes)
        
        return self._user_to_response_dto(updated_user)
    
    async def change_password(self, user_id: str, dto: ChangePasswordDTO) -> bool:
        """Altera a senha de um usuário"""
        success = await self.user_service.change_password(
            user_id=user_id,
            current_password=dto.current_password,
            new_password=dto.new_password
        )
        if self.event_log and success:
            await self.event_log.log_user_updated(user_id, changes={"password": "changed"})
        return success
    
    async def activate_user(self, user_id: str) -> Optional[UserResponseDTO]:
        """Ativa um usuário"""
        user = await self.user_repository.find_by_id(user_id)
        if not user:
            return None
        
        user.activate()
        updated_user = await self.user_repository.update(user)
        if self.event_log:
            await self.event_log.log_user_status(user_id, EventAction.ACTIVATE)
        
        return self._user_to_response_dto(updated_user)
    
    async def deactivate_user(self, user_id: str) -> Optional[UserResponseDTO]:
        """Desativa um usuário"""
        user = await self.user_repository.find_by_id(user_id)
        if not user:
            return None
        
        user.deactivate()
        updated_user = await self.user_repository.update(user)
        if self.event_log:
            await self.event_log.log_user_status(user_id, EventAction.DEACTIVATE)
        
        return self._user_to_response_dto(updated_user)
    
    async def suspend_user(self, user_id: str) -> Optional[UserResponseDTO]:
        """Suspende um usuário"""
        user = await self.user_repository.find_by_id(user_id)
        if not user:
            return None
        
        user.suspend()
        updated_user = await self.user_repository.update(user)
        if self.event_log:
            await self.event_log.log_user_status(user_id, EventAction.SUSPEND)
        
        return self._user_to_response_dto(updated_user)
    
    async def list_users(self, limit: int = 100, offset: int = 0) -> List[UserResponseDTO]:
        """Lista usuários com paginação"""
        users = await self.user_repository.find_all(limit=limit, offset=offset)
        return [self._user_to_response_dto(user) for user in users]
    
    async def delete_user(self, user_id: str) -> bool:
        """Remove um usuário"""
        return await self.user_repository.delete(user_id)
    
    def _user_to_response_dto(self, user: User) -> UserResponseDTO:
        """Converte uma entidade User para UserResponseDTO"""
        return UserResponseDTO(
            id=user.id,
            name=user.name,
            email=user.email.value,
            cpf=str(user.cpf),
            phone=str(user.phone),
            street=user.address.street,
            number=user.address.number,
            complement=user.address.complement,
            neighborhood=user.address.neighborhood,
            city=user.address.city,
            state=user.address.state,
            zip_code=user.address.zip_code,
            status=user.status.value,
            last_login=user.last_login,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
