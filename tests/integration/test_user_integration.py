import pytest
import asyncio
from unittest.mock import AsyncMock
from datetime import datetime

from src.application.use_cases.user_use_cases import UserUseCases
from src.application.dto.user_dto import CreateUserDTO, LoginDTO, UpdateUserDTO, ChangePasswordDTO
from src.domain.entities.user import User, UserStatus
from src.domain.repositories.user_repository import UserRepository
from src.domain.services.user_service import UserDomainService
from src.domain.value_objects.common import Email, CPF, Phone, Address


class MockUserRepository(UserRepository):
    """Mock do repositório de usuários para testes"""
    
    def __init__(self):
        self.users = {}
        self.emails = set()
        self.cpfs = set()
    
    async def save(self, user: User) -> User:
        self.users[user.id] = user
        self.emails.add(user.email.value)
        self.cpfs.add(user.cpf.value)
        return user
    
    async def find_by_id(self, user_id: str) -> User:
        return self.users.get(user_id)
    
    async def find_by_email(self, email: Email) -> User:
        for user in self.users.values():
            if user.email.value == email.value:
                return user
        return None
    
    async def find_by_cpf(self, cpf: CPF) -> User:
        for user in self.users.values():
            if user.cpf.value == cpf.value:
                return user
        return None
    
    async def find_all(self, limit: int = 100, offset: int = 0) -> list:
        return list(self.users.values())[offset:offset+limit]
    
    async def update(self, user: User) -> User:
        if user.id in self.users:
            self.users[user.id] = user
            return user
        raise ValueError("Usuário não encontrado")
    
    async def delete(self, user_id: str) -> bool:
        if user_id in self.users:
            user = self.users[user_id]
            self.emails.discard(user.email.value)
            self.cpfs.discard(user.cpf.value)
            del self.users[user_id]
            return True
        return False
    
    async def exists_by_email(self, email: Email) -> bool:
        return email.value in self.emails
    
    async def exists_by_cpf(self, cpf: CPF) -> bool:
        return cpf.value in self.cpfs


class TestUserUseCases:
    """Testes de integração para os use cases de usuário"""
    
    @pytest.fixture
    def user_repository(self):
        return MockUserRepository()
    
    @pytest.fixture
    def user_service(self, user_repository):
        return UserDomainService(user_repository)
    
    @pytest.fixture
    def user_use_cases(self, user_repository, user_service):
        return UserUseCases(user_repository, user_service)
    
    @pytest.fixture
    def create_user_dto(self):
        return CreateUserDTO(
            name="João Silva",
            email="joao@example.com",
            cpf="11144477735",
            phone="11987654321",
            street="Rua das Flores",
            number="123",
            complement="Apto 45",
            neighborhood="Centro",
            city="São Paulo",
            state="SP",
            zip_code="01234567",
            password="password123"
        )
    
    @pytest.mark.asyncio
    async def test_create_user_success(self, user_use_cases, create_user_dto):
        """Testa criação de usuário com sucesso"""
        result = await user_use_cases.create_user(create_user_dto)
        
        assert result.name == "João Silva"
        assert result.email == "joao@example.com"
        assert result.cpf == "111.444.777-35"
        assert result.phone == "(11) 9 8765-4321"
        assert result.status == "active"
        assert result.id is not None
    
    @pytest.mark.asyncio
    async def test_create_user_with_duplicate_email_should_fail(self, user_use_cases, create_user_dto):
        """Testa criação de usuário com email duplicado"""
        # Cria o primeiro usuário
        await user_use_cases.create_user(create_user_dto)
        
        # Tenta criar outro usuário com o mesmo email
        duplicate_dto = CreateUserDTO(
            name="Maria Silva",
            email="joao@example.com",  # Email duplicado
            cpf="98765432109",
            phone="11888777666",
            street="Outra Rua",
            number="456",
            complement="",
            neighborhood="Outro Bairro",
            city="São Paulo",
            state="SP",
            zip_code="87654321",
            password="password456"
        )
        
        with pytest.raises(ValueError, match="Já existe um usuário com este email"):
            await user_use_cases.create_user(duplicate_dto)
    
    @pytest.mark.asyncio
    async def test_create_user_with_duplicate_cpf_should_fail(self, user_use_cases, create_user_dto):
        """Testa criação de usuário com CPF duplicado"""
        # Cria o primeiro usuário
        await user_use_cases.create_user(create_user_dto)
        
        # Tenta criar outro usuário com o mesmo CPF
        duplicate_dto = CreateUserDTO(
            name="Maria Silva",
            email="maria@example.com",
            cpf="11144477735",  # CPF duplicado
            phone="11888777666",
            street="Outra Rua",
            number="456",
            complement="",
            neighborhood="Outro Bairro",
            city="São Paulo",
            state="SP",
            zip_code="87654321",
            password="password456"
        )
        
        with pytest.raises(ValueError, match="Já existe um usuário com este CPF"):
            await user_use_cases.create_user(duplicate_dto)
    
    @pytest.mark.asyncio
    async def test_authenticate_user_success(self, user_use_cases, create_user_dto):
        """Testa autenticação de usuário com sucesso"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Autentica o usuário
        login_dto = LoginDTO(email="joao@example.com", password="password123")
        result = await user_use_cases.authenticate_user(login_dto)
        
        assert result is not None
        assert result.id == created_user.id
        assert result.email == "joao@example.com"
    
    @pytest.mark.asyncio
    async def test_authenticate_user_with_wrong_password_should_fail(self, user_use_cases, create_user_dto):
        """Testa autenticação com senha incorreta"""
        # Cria um usuário
        await user_use_cases.create_user(create_user_dto)
        
        # Tenta autenticar com senha incorreta
        login_dto = LoginDTO(email="joao@example.com", password="wrong_password")
        result = await user_use_cases.authenticate_user(login_dto)
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_authenticate_user_with_nonexistent_email_should_fail(self, user_use_cases):
        """Testa autenticação com email inexistente"""
        login_dto = LoginDTO(email="nonexistent@example.com", password="password123")
        result = await user_use_cases.authenticate_user(login_dto)
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_get_user_by_id_success(self, user_use_cases, create_user_dto):
        """Testa busca de usuário por ID com sucesso"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Busca o usuário pelo ID
        result = await user_use_cases.get_user_by_id(created_user.id)
        
        assert result is not None
        assert result.id == created_user.id
        assert result.name == "João Silva"
    
    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found(self, user_use_cases):
        """Testa busca de usuário por ID inexistente"""
        result = await user_use_cases.get_user_by_id("nonexistent_id")
        assert result is None
    
    @pytest.mark.asyncio
    async def test_update_user_success(self, user_use_cases, create_user_dto):
        """Testa atualização de usuário com sucesso"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Atualiza o usuário
        update_dto = UpdateUserDTO(
            name="João Santos",
            phone="11999888777",
            city="Rio de Janeiro",
            state="RJ"
        )
        
        result = await user_use_cases.update_user(created_user.id, update_dto)
        
        assert result is not None
        assert result.name == "João Santos"
        assert result.phone == "(11) 9 9988-8777"
        assert result.city == "Rio de Janeiro"
        assert result.state == "RJ"
    
    @pytest.mark.asyncio
    async def test_change_password_success(self, user_use_cases, create_user_dto):
        """Testa alteração de senha com sucesso"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Altera a senha
        change_password_dto = ChangePasswordDTO(
            current_password="password123",
            new_password="new_password123"
        )
        
        result = await user_use_cases.change_password(created_user.id, change_password_dto)
        assert result is True
        
        # Testa autenticação com a nova senha
        login_dto = LoginDTO(email="joao@example.com", password="new_password123")
        auth_result = await user_use_cases.authenticate_user(login_dto)
        assert auth_result is not None
    
    @pytest.mark.asyncio
    async def test_change_password_with_wrong_current_password_should_fail(self, user_use_cases, create_user_dto):
        """Testa alteração de senha com senha atual incorreta"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Tenta alterar a senha com senha atual incorreta
        change_password_dto = ChangePasswordDTO(
            current_password="wrong_password",
            new_password="new_password123"
        )
        
        with pytest.raises(ValueError, match="Senha atual incorreta"):
            await user_use_cases.change_password(created_user.id, change_password_dto)
    
    @pytest.mark.asyncio
    async def test_activate_user_success(self, user_use_cases, create_user_dto):
        """Testa ativação de usuário"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Desativa o usuário primeiro
        await user_use_cases.deactivate_user(created_user.id)
        
        # Ativa o usuário
        result = await user_use_cases.activate_user(created_user.id)
        
        assert result is not None
        assert result.status == "active"
    
    @pytest.mark.asyncio
    async def test_deactivate_user_success(self, user_use_cases, create_user_dto):
        """Testa desativação de usuário"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Desativa o usuário
        result = await user_use_cases.deactivate_user(created_user.id)
        
        assert result is not None
        assert result.status == "inactive"
    
    @pytest.mark.asyncio
    async def test_list_users_success(self, user_use_cases, create_user_dto):
        """Testa listagem de usuários"""
        # Cria alguns usuários
        await user_use_cases.create_user(create_user_dto)
        
        create_user_dto.email = "maria@example.com"
        create_user_dto.cpf = "98765432109"
        create_user_dto.name = "Maria Silva"
        await user_use_cases.create_user(create_user_dto)
        
        # Lista os usuários
        result = await user_use_cases.list_users(limit=10, offset=0)
        
        assert len(result) == 2
        assert any(user.name == "João Silva" for user in result)
        assert any(user.name == "Maria Silva" for user in result)
    
    @pytest.mark.asyncio
    async def test_delete_user_success(self, user_use_cases, create_user_dto):
        """Testa remoção de usuário"""
        # Cria um usuário
        created_user = await user_use_cases.create_user(create_user_dto)
        
        # Remove o usuário
        result = await user_use_cases.delete_user(created_user.id)
        assert result is True
        
        # Verifica se o usuário foi removido
        get_result = await user_use_cases.get_user_by_id(created_user.id)
        assert get_result is None
