from dataclasses import dataclass
from typing import Optional
from datetime import datetime, date
from ...domain.entities.rental import RentalStatus


@dataclass
class CreateRentalDTO:
    """DTO para criação de aluguel"""
    property_id: str
    tenant_id: str
    start_date: date
    end_date: date
    monthly_rent_amount: int  # Em centavos
    deposit_amount: int  # Em centavos
    monthly_rent_currency: Optional[str] = "BRL"
    deposit_currency: Optional[str] = "BRL"


@dataclass
class UpdateRentalDTO:
    """DTO para atualização de aluguel"""
    end_date: Optional[date] = None
    monthly_rent_amount: Optional[int] = None  # Em centavos
    monthly_rent_currency: Optional[str] = None


@dataclass
class RentalResponseDTO:
    """DTO de resposta para aluguel"""
    id: str
    property_id: str
    tenant_id: str
    landlord_id: str
    start_date: date
    end_date: date
    monthly_rent_amount: int  # Em centavos
    monthly_rent_currency: str
    monthly_rent_formatted: str  # Ex: "R$ 1.500,00"
    deposit_amount: int  # Em centavos
    deposit_currency: str
    deposit_formatted: str  # Ex: "R$ 3.000,00"
    total_contract_value: int  # Em centavos
    total_contract_formatted: str  # Ex: "R$ 18.000,00"
    status: RentalStatus
    contract_signed_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    cancellation_reason: Optional[str]
    days_remaining: int
    is_expired: bool
    created_at: datetime
    updated_at: datetime


@dataclass
class CancelRentalDTO:
    """DTO para cancelamento de aluguel"""
    reason: str


@dataclass
class ExtendRentalDTO:
    """DTO para extensão de aluguel"""
    new_end_date: date


@dataclass
class UpdateRentDTO:
    """DTO para atualização do valor do aluguel"""
    new_rent_amount: float
