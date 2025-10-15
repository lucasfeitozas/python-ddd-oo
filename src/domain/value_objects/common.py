from dataclasses import dataclass
import re
from typing import Union


@dataclass(frozen=True)
class Email:
    """Value object para representar um email válido"""
    value: str
    
    def __post_init__(self):
        if not self.value:
            raise ValueError("Email não pode ser vazio")
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, self.value):
            raise ValueError(f"Email inválido: {self.value}")
    
    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class CPF:
    """Value object para representar um CPF válido"""
    value: str
    
    def __post_init__(self):
        if not self.value:
            raise ValueError("CPF não pode ser vazio")
        
        # Remove pontos e hífens
        cpf_clean = re.sub(r'[^\d]', '', self.value)
        
        if len(cpf_clean) != 11:
            raise ValueError("CPF deve ter 11 dígitos")
        
        if not self._is_valid_cpf(cpf_clean):
            raise ValueError(f"CPF inválido: {self.value}")
        
        object.__setattr__(self, 'value', cpf_clean)
    
    def _is_valid_cpf(self, cpf: str) -> bool:
        """Valida CPF usando algoritmo oficial"""
        # Verifica se todos os dígitos são iguais
        if cpf == cpf[0] * 11:
            return False
        
        # Calcula primeiro dígito verificador
        sum1 = sum(int(cpf[i]) * (10 - i) for i in range(9))
        digit1 = 11 - (sum1 % 11)
        if digit1 >= 10:
            digit1 = 0
        
        # Calcula segundo dígito verificador
        sum2 = sum(int(cpf[i]) * (11 - i) for i in range(10))
        digit2 = 11 - (sum2 % 11)
        if digit2 >= 10:
            digit2 = 0
        
        return cpf[-2:] == f"{digit1}{digit2}"
    
    def __str__(self) -> str:
        return f"{self.value[:3]}.{self.value[3:6]}.{self.value[6:9]}-{self.value[9:]}"


@dataclass(frozen=True)
class Phone:
    """Value object para representar um telefone válido"""
    value: str
    
    def __post_init__(self):
        if not self.value:
            raise ValueError("Telefone não pode ser vazio")
        
        # Remove caracteres não numéricos
        phone_clean = re.sub(r'[^\d]', '', self.value)
        
        if len(phone_clean) not in [10, 11]:
            raise ValueError("Telefone deve ter 10 ou 11 dígitos")
        
        object.__setattr__(self, 'value', phone_clean)
    
    def __str__(self) -> str:
        if len(self.value) == 11:
            return f"({self.value[:2]}) {self.value[2]} {self.value[3:7]}-{self.value[7:]}"
        else:
            return f"({self.value[:2]}) {self.value[2:6]}-{self.value[6:]}"


@dataclass(frozen=True)
class Money:
    """Value object para representar valores monetários"""
    amount: Union[int, float]
    currency: str = "BRL"
    
    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Valor monetário não pode ser negativo")
        
        if not self.currency:
            raise ValueError("Moeda não pode ser vazia")
        
        # Converte para centavos para evitar problemas de ponto flutuante
        object.__setattr__(self, 'amount', round(self.amount * 100))
    
    @property
    def value(self) -> float:
        """Retorna o valor em unidades monetárias"""
        return self.amount / 100
    
    def __str__(self) -> str:
        return f"{self.currency} {self.value:.2f}"

    def formatted(self) -> str:
        """Retorna representação formatada, útil para DTOs/respostas"""
        return f"{self.currency} {self.value:.2f}"
    
    def __add__(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Não é possível somar moedas diferentes")
        
        return Money((self.amount + other.amount) / 100, self.currency)
    
    def __sub__(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Não é possível subtrair moedas diferentes")
        
        new_amount = (self.amount - other.amount) / 100
        if new_amount < 0:
            raise ValueError("Resultado não pode ser negativo")
        
        return Money(new_amount, self.currency)


@dataclass(frozen=True)
class Address:
    """Value object para representar um endereço"""
    street: str
    number: str
    complement: str
    neighborhood: str
    city: str
    state: str
    zip_code: str
    
    def __post_init__(self):
        if not self.street.strip():
            raise ValueError("Rua não pode ser vazia")
        
        if not self.number.strip():
            raise ValueError("Número não pode ser vazio")
        
        if not self.neighborhood.strip():
            raise ValueError("Bairro não pode ser vazio")
        
        if not self.city.strip():
            raise ValueError("Cidade não pode ser vazia")
        
        if not self.state.strip():
            raise ValueError("Estado não pode ser vazio")
        
        # Valida CEP
        zip_clean = re.sub(r'[^\d]', '', self.zip_code)
        if len(zip_clean) != 8:
            raise ValueError("CEP deve ter 8 dígitos")
        
        object.__setattr__(self, 'zip_code', zip_clean)
    
    def __str__(self) -> str:
        complement_str = f", {self.complement}" if self.complement.strip() else ""
        zip_formatted = f"{self.zip_code[:5]}-{self.zip_code[5:]}"
        return f"{self.street}, {self.number}{complement_str}, {self.neighborhood}, {self.city}/{self.state} - {zip_formatted}"
