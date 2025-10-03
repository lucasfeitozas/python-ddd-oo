from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional
from enum import Enum

from .base import BaseEntity
from ..value_objects.common import Money


class RentalStatus(Enum):
    PENDING = "pending"
    ACTIVE = "active"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


@dataclass
class Rental(BaseEntity):
    """Entidade Aluguel representando um contrato de aluguel"""
    property_id: str
    tenant_id: str
    landlord_id: str
    start_date: date
    end_date: date
    monthly_rent: Money
    deposit_amount: Money
    status: RentalStatus = RentalStatus.PENDING
    contract_signed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    
    def __post_init__(self):
        super().__post_init__()
        if not self.property_id:
            raise ValueError("ID do imóvel não pode ser vazio")
        
        if not self.tenant_id:
            raise ValueError("ID do inquilino não pode ser vazio")
        
        if not self.landlord_id:
            raise ValueError("ID do proprietário não pode ser vazio")
        
        if self.start_date >= self.end_date:
            raise ValueError("Data de início deve ser anterior à data de fim")
        
        if self.start_date < date.today():
            raise ValueError("Data de início não pode ser no passado")
    
    def sign_contract(self) -> None:
        """Assina o contrato de aluguel"""
        if self.status != RentalStatus.PENDING:
            raise ValueError("Apenas contratos pendentes podem ser assinados")
        
        self.status = RentalStatus.ACTIVE
        self.contract_signed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def cancel_rental(self, reason: str) -> None:
        """Cancela o aluguel"""
        if not reason or not reason.strip():
            raise ValueError("Motivo do cancelamento não pode ser vazio")
        
        if self.status in [RentalStatus.CANCELLED, RentalStatus.COMPLETED]:
            raise ValueError("Aluguel já foi cancelado ou finalizado")
        
        self.status = RentalStatus.CANCELLED
        self.cancelled_at = datetime.utcnow()
        self.cancellation_reason = reason.strip()
        self.updated_at = datetime.utcnow()
    
    def complete_rental(self) -> None:
        """Finaliza o aluguel"""
        if self.status != RentalStatus.ACTIVE:
            raise ValueError("Apenas aluguéis ativos podem ser finalizados")
        
        self.status = RentalStatus.COMPLETED
        self.updated_at = datetime.utcnow()
    
    def extend_rental(self, new_end_date: date) -> None:
        """Estende o período do aluguel"""
        if self.status != RentalStatus.ACTIVE:
            raise ValueError("Apenas aluguéis ativos podem ser estendidos")
        
        if new_end_date <= self.end_date:
            raise ValueError("Nova data de fim deve ser posterior à data atual de fim")
        
        self.end_date = new_end_date
        self.updated_at = datetime.utcnow()
    
    def update_rent_amount(self, new_rent: Money) -> None:
        """Atualiza o valor do aluguel"""
        if self.status != RentalStatus.ACTIVE:
            raise ValueError("Apenas aluguéis ativos podem ter o valor alterado")
        
        self.monthly_rent = new_rent
        self.updated_at = datetime.utcnow()
    
    def is_active(self) -> bool:
        """Verifica se o aluguel está ativo"""
        return self.status == RentalStatus.ACTIVE
    
    def is_expired(self) -> bool:
        """Verifica se o aluguel expirou"""
        return self.end_date < date.today() and self.status == RentalStatus.ACTIVE
    
    def days_remaining(self) -> int:
        """Retorna quantos dias restam no contrato"""
        if self.status != RentalStatus.ACTIVE:
            return 0
        
        remaining = (self.end_date - date.today()).days
        return max(0, remaining)
    
    def total_contract_value(self) -> Money:
        """Calcula o valor total do contrato"""
        if self.status == RentalStatus.PENDING:
            months = (self.end_date.year - self.start_date.year) * 12 + (self.end_date.month - self.start_date.month)
            if self.end_date.day > self.start_date.day:
                months += 1
        else:
            # Para contratos ativos, calcula baseado no período real
            months = (self.end_date.year - self.start_date.year) * 12 + (self.end_date.month - self.start_date.month)
            if self.end_date.day >= self.start_date.day:
                months += 1
        
        total_rent = Money(self.monthly_rent.value * months, self.monthly_rent.currency)
        return total_rent + self.deposit_amount
