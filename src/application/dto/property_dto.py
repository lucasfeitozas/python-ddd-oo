from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime
from ...domain.entities.property import PropertyType, PropertyStatus


@dataclass
class CreatePropertyDTO:
    """DTO para criação de imóvel"""
    title: str
    description: str
    property_type: PropertyType
    street: str
    number: str
    neighborhood: str
    city: str
    state: str
    zip_code: str
    rent_price_amount: int  # Em centavos
    area_m2: float
    bedrooms: int
    bathrooms: int
    parking_spaces: int
    owner_id: str
    complement: Optional[str] = None
    rent_price_currency: Optional[str] = "BRL"
    amenities: Optional[List[str]] = None
    images: Optional[List[str]] = None


@dataclass
class UpdatePropertyDTO:
    """DTO para atualização de imóvel"""
    title: Optional[str] = None
    description: Optional[str] = None
    street: Optional[str] = None
    number: Optional[str] = None
    complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    rent_price_amount: Optional[int] = None  # Em centavos
    rent_price_currency: Optional[str] = None
    amenities: Optional[List[str]] = None
    images: Optional[List[str]] = None


@dataclass
class PropertyResponseDTO:
    """DTO de resposta para imóvel"""
    id: str
    title: str
    description: str
    property_type: PropertyType
    street: str
    number: str
    complement: Optional[str]
    neighborhood: str
    city: str
    state: str
    zip_code: str
    rent_price_amount: int  # Em centavos
    rent_price_currency: str
    rent_price_formatted: str  # Ex: "R$ 1.500,00"
    area_m2: float
    bedrooms: int
    bathrooms: int
    parking_spaces: int
    amenities: List[str]
    images: List[str]
    owner_id: str
    status: PropertyStatus
    created_at: datetime
    updated_at: datetime


@dataclass
class PropertySearchDTO:
    """DTO para busca de imóveis"""
    city: Optional[str] = None
    property_type: Optional[PropertyType] = None
    min_price: Optional[int] = None  # Em centavos
    max_price: Optional[int] = None  # Em centavos
    min_bedrooms: Optional[int] = None
    min_bathrooms: Optional[int] = None
    min_area: Optional[float] = None
    search_term: Optional[str] = None
    limit: int = 100
    offset: int = 0
