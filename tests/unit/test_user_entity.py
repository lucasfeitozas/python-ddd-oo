import pytest
from datetime import datetime

from src.domain.entities.user import User, UserStatus
from src.domain.value_objects.common import Email, CPF, Phone, Address


class TestUser:
    """Testes unitários para a entidade User"""
    
    def test_create_valid_user(self):
        """Testa criação de usuário válido"""
        email = Email("test@example.com")
        cpf = CPF("11144477735")  # CPF válido
        phone = Phone("11987654321")
        address = Address(
            street="Rua das Flores",
            number="123",
            complement="Apto 45",
            neighborhood="Centro",
            city="São Paulo",
            state="SP",
            zip_code="01234567"
        )
        
        user = User(
            name="João Silva",
            email=email,
            cpf=cpf,
            phone=phone,
            address=address,
            password_hash="hashed_password"
        )
        
        assert user.name == "João Silva"
        assert user.email == email
        assert user.cpf == cpf
        assert user.phone == phone
        assert user.address == address
        assert user.password_hash == "hashed_password"
        assert user.status == UserStatus.ACTIVE
        assert user.is_active() == True
        assert user.can_login() == True
    
    def test_create_user_with_empty_name_should_raise_error(self):
        """Testa criação de usuário com nome vazio"""
        with pytest.raises(ValueError, match="Nome não pode ser vazio"):
            User(
                name="",
                email=Email("test@example.com"),
                cpf=CPF("11144477735"),  # CPF válido
                phone=Phone("11987654321"),
                address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
                password_hash="hashed_password"
            )
    
    def test_create_user_with_short_name_should_raise_error(self):
        """Testa criação de usuário com nome muito curto"""
        with pytest.raises(ValueError, match="Nome deve ter pelo menos 2 caracteres"):
            User(
                name="A",
                email=Email("test@example.com"),
                cpf=CPF("11144477735"),
                phone=Phone("11987654321"),
                address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
                password_hash="hashed_password"
            )
    
    def test_create_user_with_empty_password_should_raise_error(self):
        """Testa criação de usuário com senha vazia"""
        with pytest.raises(ValueError, match="Hash da senha não pode ser vazio"):
            User(
                name="João Silva",
                email=Email("test@example.com"),
                cpf=CPF("11144477735"),
                phone=Phone("11987654321"),
                address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
                password_hash=""
            )
    
    def test_user_activate(self):
        """Testa ativação de usuário"""
        user = User(
            name="João Silva",
            email=Email("test@example.com"),
            cpf=CPF("11144477735"),
            phone=Phone("11987654321"),
            address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
            password_hash="hashed_password"
        )
        
        user.deactivate()
        assert user.status == UserStatus.INACTIVE
        assert not user.is_active()
        
        user.activate()
        assert user.status == UserStatus.ACTIVE
        assert user.is_active()
    
    def test_user_suspend(self):
        """Testa suspensão de usuário"""
        user = User(
            name="João Silva",
            email=Email("test@example.com"),
            cpf=CPF("11144477735"),
            phone=Phone("11987654321"),
            address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
            password_hash="hashed_password"
        )
        
        user.suspend()
        assert user.status == UserStatus.SUSPENDED
        assert not user.is_active()
        assert not user.can_login()
    
    def test_update_profile(self):
        """Testa atualização do perfil do usuário"""
        user = User(
            name="João Silva",
            email=Email("test@example.com"),
            cpf=CPF("11144477735"),
            phone=Phone("11987654321"),
            address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
            password_hash="hashed_password"
        )
        
        new_phone = Phone("11999888777")
        new_address = Address("Nova Rua", "456", "Casa", "Novo Bairro", "Nova Cidade", "RJ", "87654321")
        
        user.update_profile(name="João Santos", phone=new_phone, address=new_address)
        
        assert user.name == "João Santos"
        assert user.phone == new_phone
        assert user.address == new_address
    
    def test_update_last_login(self):
        """Testa atualização do último login"""
        user = User(
            name="João Silva",
            email=Email("test@example.com"),
            cpf=CPF("11144477735"),
            phone=Phone("11987654321"),
            address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
            password_hash="hashed_password"
        )
        
        assert user.last_login is None
        
        user.update_last_login()
        
        assert user.last_login is not None
        assert isinstance(user.last_login, datetime)
    
    def test_user_equality(self):
        """Testa igualdade entre usuários"""
        user1 = User(
            name="João Silva",
            email=Email("test@example.com"),
            cpf=CPF("11144477735"),
            phone=Phone("11987654321"),
            address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
            password_hash="hashed_password"
        )
        # Define o ID manualmente para o teste
        user1.id = "123"
        
        user2 = User(
            name="Maria Silva",
            email=Email("maria@example.com"),
            cpf=CPF("52998224725"),  # CPF válido diferente
            phone=Phone("11888777666"),
            address=Address("Outra Rua", "456", "", "Outro Bairro", "Outra Cidade", "RJ", "87654321"),
            password_hash="other_hash"
        )
        # Define o mesmo ID para o teste
        user2.id = "123"
        
        user3 = User(
            name="João Silva",
            email=Email("test@example.com"),
            cpf=CPF("11144477735"),
            phone=Phone("11987654321"),
            address=Address("Rua", "123", "", "Bairro", "Cidade", "SP", "12345678"),
            password_hash="hashed_password"
        )
        # Define um ID diferente
        user3.id = "456"
        
        assert user1 == user2  # Mesmo ID
        assert user1 != user3  # IDs diferentes
