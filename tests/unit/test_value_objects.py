import pytest

from src.domain.value_objects.common import Email, CPF, Phone, Money, Address


class TestEmail:
    """Testes unitários para o value object Email"""
    
    def test_create_valid_email(self):
        """Testa criação de email válido"""
        email = Email("test@example.com")
        assert email.value == "test@example.com"
        assert str(email) == "test@example.com"
    
    def test_create_email_with_empty_value_should_raise_error(self):
        """Testa criação de email com valor vazio"""
        with pytest.raises(ValueError, match="Email não pode ser vazio"):
            Email("")
    
    def test_create_invalid_email_should_raise_error(self):
        """Testa criação de email inválido"""
        invalid_emails = [
            "invalid-email",
            "@example.com",
            "test@",
            "test.example.com",
            "test@.com",
            "test@example."
        ]
        
        for invalid_email in invalid_emails:
            with pytest.raises(ValueError, match="Email inválido"):
                Email(invalid_email)
    
    def test_email_equality(self):
        """Testa igualdade entre emails"""
        email1 = Email("test@example.com")
        email2 = Email("test@example.com")
        email3 = Email("other@example.com")
        
        assert email1 == email2
        assert email1 != email3


class TestCPF:
    """Testes unitários para o value object CPF"""
    
    def test_create_valid_cpf(self):
        """Testa criação de CPF válido"""
        cpf = CPF("11144477735")  # CPF válido
        assert cpf.value == "11144477735"
        assert str(cpf) == "111.444.777-35"
    
    def test_create_cpf_with_formatting(self):
        """Testa criação de CPF com formatação"""
        cpf = CPF("111.444.777-35")
        assert cpf.value == "11144477735"
        assert str(cpf) == "111.444.777-35"
    
    def test_create_cpf_with_empty_value_should_raise_error(self):
        """Testa criação de CPF com valor vazio"""
        with pytest.raises(ValueError, match="CPF não pode ser vazio"):
            CPF("")
    
    def test_create_cpf_with_wrong_length_should_raise_error(self):
        """Testa criação de CPF com tamanho incorreto"""
        with pytest.raises(ValueError, match="CPF deve ter 11 dígitos"):
            CPF("123456789")
    
    def test_create_invalid_cpf_should_raise_error(self):
        """Testa criação de CPF inválido"""
        invalid_cpfs = [
            "11111111111",  # Todos os dígitos iguais
            "12345678901",  # Sequência inválida
            "00000000000"   # Zeros
        ]
        
        for invalid_cpf in invalid_cpfs:
            with pytest.raises(ValueError, match="CPF inválido"):
                CPF(invalid_cpf)


class TestPhone:
    """Testes unitários para o value object Phone"""
    
    def test_create_valid_phone_with_11_digits(self):
        """Testa criação de telefone válido com 11 dígitos"""
        phone = Phone("11987654321")
        assert phone.value == "11987654321"
        assert str(phone) == "(11) 9 8765-4321"
    
    def test_create_valid_phone_with_10_digits(self):
        """Testa criação de telefone válido com 10 dígitos"""
        phone = Phone("1133334444")
        assert phone.value == "1133334444"
        assert str(phone) == "(11) 3333-4444"
    
    def test_create_phone_with_formatting(self):
        """Testa criação de telefone com formatação"""
        phone = Phone("(11) 9 8765-4321")
        assert phone.value == "11987654321"
    
    def test_create_phone_with_empty_value_should_raise_error(self):
        """Testa criação de telefone com valor vazio"""
        with pytest.raises(ValueError, match="Telefone não pode ser vazio"):
            Phone("")
    
    def test_create_phone_with_wrong_length_should_raise_error(self):
        """Testa criação de telefone com tamanho incorreto"""
        with pytest.raises(ValueError, match="Telefone deve ter 10 ou 11 dígitos"):
            Phone("123456789")


class TestMoney:
    """Testes unitários para o value object Money"""
    
    def test_create_valid_money(self):
        """Testa criação de valor monetário válido"""
        money = Money(100.50)
        assert money.value == 100.50
        assert money.currency == "BRL"
        assert str(money) == "BRL 100.50"
    
    def test_create_money_with_different_currency(self):
        """Testa criação de valor monetário com moeda diferente"""
        money = Money(50.75, "USD")
        assert money.value == 50.75
        assert money.currency == "USD"
        assert str(money) == "USD 50.75"
    
    def test_create_money_with_negative_value_should_raise_error(self):
        """Testa criação de valor monetário negativo"""
        with pytest.raises(ValueError, match="Valor monetário não pode ser negativo"):
            Money(-10.0)
    
    def test_create_money_with_empty_currency_should_raise_error(self):
        """Testa criação de valor monetário com moeda vazia"""
        with pytest.raises(ValueError, match="Moeda não pode ser vazia"):
            Money(100.0, "")
    
    def test_money_addition(self):
        """Testa soma de valores monetários"""
        money1 = Money(100.50)
        money2 = Money(50.25)
        result = money1 + money2
        
        assert result.value == 150.75
        assert result.currency == "BRL"
    
    def test_money_subtraction(self):
        """Testa subtração de valores monetários"""
        money1 = Money(100.50)
        money2 = Money(50.25)
        result = money1 - money2
        
        assert result.value == 50.25
        assert result.currency == "BRL"
    
    def test_money_addition_different_currencies_should_raise_error(self):
        """Testa soma de valores com moedas diferentes"""
        money1 = Money(100.0, "BRL")
        money2 = Money(50.0, "USD")
        
        with pytest.raises(ValueError, match="Não é possível somar moedas diferentes"):
            money1 + money2
    
    def test_money_subtraction_negative_result_should_raise_error(self):
        """Testa subtração que resulta em valor negativo"""
        money1 = Money(50.0)
        money2 = Money(100.0)
        
        with pytest.raises(ValueError, match="Resultado não pode ser negativo"):
            money1 - money2


class TestAddress:
    """Testes unitários para o value object Address"""
    
    def test_create_valid_address(self):
        """Testa criação de endereço válido"""
        address = Address(
            street="Rua das Flores",
            number="123",
            complement="Apto 45",
            neighborhood="Centro",
            city="São Paulo",
            state="SP",
            zip_code="01234567"
        )
        
        assert address.street == "Rua das Flores"
        assert address.number == "123"
        assert address.complement == "Apto 45"
        assert address.neighborhood == "Centro"
        assert address.city == "São Paulo"
        assert address.state == "SP"
        assert address.zip_code == "01234567"
    
    def test_create_address_with_formatted_zip_code(self):
        """Testa criação de endereço com CEP formatado"""
        address = Address("Rua", "123", "", "Bairro", "Cidade", "SP", "01234-567")
        assert address.zip_code == "01234567"
    
    def test_create_address_with_empty_required_fields_should_raise_error(self):
        """Testa criação de endereço com campos obrigatórios vazios"""
        required_fields = [
            ("street", "Rua não pode ser vazia"),
            ("number", "Número não pode ser vazio"),
            ("neighborhood", "Bairro não pode ser vazio"),
            ("city", "Cidade não pode ser vazia"),
            ("state", "Estado não pode ser vazio")
        ]
        
        for field, error_message in required_fields:
            kwargs = {
                "street": "Rua",
                "number": "123",
                "complement": "",
                "neighborhood": "Bairro",
                "city": "Cidade",
                "state": "SP",
                "zip_code": "12345678"
            }
            kwargs[field] = ""
            
            with pytest.raises(ValueError, match=error_message):
                Address(**kwargs)
    
    def test_create_address_with_invalid_zip_code_should_raise_error(self):
        """Testa criação de endereço com CEP inválido"""
        with pytest.raises(ValueError, match="CEP deve ter 8 dígitos"):
            Address("Rua", "123", "", "Bairro", "Cidade", "SP", "1234567")
    
    def test_address_string_representation(self):
        """Testa representação em string do endereço"""
        address = Address(
            street="Rua das Flores",
            number="123",
            complement="Apto 45",
            neighborhood="Centro",
            city="São Paulo",
            state="SP",
            zip_code="01234567"
        )
        
        expected = "Rua das Flores, 123, Apto 45, Centro, São Paulo/SP - 01234-567"
        assert str(address) == expected
    
    def test_address_string_representation_without_complement(self):
        """Testa representação em string do endereço sem complemento"""
        address = Address(
            street="Rua das Flores",
            number="123",
            complement="",
            neighborhood="Centro",
            city="São Paulo",
            state="SP",
            zip_code="01234567"
        )
        
        expected = "Rua das Flores, 123, Centro, São Paulo/SP - 01234-567"
        assert str(address) == expected
