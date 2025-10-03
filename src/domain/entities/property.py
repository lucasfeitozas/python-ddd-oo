from dataclasses import dataclass
from typing import Optional, List
from enum import Enum
from datetime import datetime

from .base import BaseEntity
from ..value_objects.common import Money, Address


class PropertyType(Enum):
    APARTMENT = "apartment"
    HOUSE = "house"
    COMMERCIAL = "commercial"
    LAND = "land"


class PropertyStatus(Enum):
    AVAILABLE = "available"
    RENTED = "rented"
    MAINTENANCE = "maintenance"
    UNAVAILABLE = "unavailable"


@dataclass
class Property(BaseEntity):
    """Entidade Imóvel representando um imóvel no sistema"""
    title: str
    description: str
    property_type: PropertyType
    address: Address
    rent_price: Money
    area_m2: float
    bedrooms: int
    bathrooms: int
    parking_spaces: int
    amenities: List[str]
    owner_id: str
    status: PropertyStatus = PropertyStatus.AVAILABLE
    images: List[str] = None
    
    def __post_init__(self):
        # Inicializa a BaseEntity
        BaseEntity.__init__(self)
        
        if not self.title or not self.title.strip():
            raise ValueError("Título não pode ser vazio")
        
        if len(self.title.strip()) < 5:
            raise ValueError("Título deve ter pelo menos 5 caracteres")
        
        if not self.description or not self.description.strip():
            raise ValueError("Descrição não pode ser vazia")
        
        if len(self.description.strip()) < 10:
            raise ValueError("Descrição deve ter pelo menos 10 caracteres")
        
        if self.area_m2 <= 0:
            raise ValueError("Área deve ser maior que zero")
        
        if self.bedrooms < 0:
            raise ValueError("Número de quartos não pode ser negativo")
        
        if self.bathrooms <= 0:
            raise ValueError("Número de banheiros deve ser maior que zero")
        
        if self.parking_spaces < 0:
            raise ValueError("Número de vagas não pode ser negativo")
        
        if not self.owner_id:
            raise ValueError("ID do proprietário não pode ser vazio")
        
        if self.amenities is None:
            self.amenities = []
        
        if self.images is None:
            self.images = []
    
    def update_details(self, title: Optional[str] = None, description: Optional[str] = None,
                      rent_price: Optional[Money] = None, amenities: Optional[List[str]] = None) -> None:
        """Atualiza os detalhes do imóvel"""
        if title and title.strip():
            if len(title.strip()) < 5:
                raise ValueError("Título deve ter pelo menos 5 caracteres")
            self.title = title.strip()
        
        if description and description.strip():
            if len(description.strip()) < 10:
                raise ValueError("Descrição deve ter pelo menos 10 caracteres")
            self.description = description.strip()
        
        if rent_price:
            self.rent_price = rent_price
        
        if amenities is not None:
            self.amenities = amenities
        
        self.updated_at = datetime.utcnow()
    
    def add_amenity(self, amenity: str) -> None:
        """Adiciona uma comodidade ao imóvel"""
        if not amenity or not amenity.strip():
            raise ValueError("Comodidade não pode ser vazia")
        
        amenity_clean = amenity.strip().lower()
        if amenity_clean not in [a.lower() for a in self.amenities]:
            self.amenities.append(amenity.strip())
            self.updated_at = datetime.utcnow()
    
    def remove_amenity(self, amenity: str) -> None:
        """Remove uma comodidade do imóvel"""
        if not amenity or not amenity.strip():
            return
        
        amenity_clean = amenity.strip()
        self.amenities = [a for a in self.amenities if a.lower() != amenity_clean.lower()]
        self.updated_at = datetime.utcnow()
    
    def add_image(self, image_url: str) -> None:
        """Adiciona uma imagem ao imóvel"""
        if not image_url or not image_url.strip():
            raise ValueError("URL da imagem não pode ser vazia")
        
        if image_url.strip() not in self.images:
            self.images.append(image_url.strip())
            self.updated_at = datetime.utcnow()
    
    def remove_image(self, image_url: str) -> None:
        """Remove uma imagem do imóvel"""
        if image_url and image_url.strip() in self.images:
            self.images.remove(image_url.strip())
            self.updated_at = datetime.utcnow()
    
    def mark_as_rented(self) -> None:
        """Marca o imóvel como alugado"""
        self.status = PropertyStatus.RENTED
        self.updated_at = datetime.utcnow()
    
    def mark_as_available(self) -> None:
        """Marca o imóvel como disponível"""
        self.status = PropertyStatus.AVAILABLE
        self.updated_at = datetime.utcnow()
    
    def mark_as_maintenance(self) -> None:
        """Marca o imóvel como em manutenção"""
        self.status = PropertyStatus.MAINTENANCE
        self.updated_at = datetime.utcnow()
    
    def mark_as_unavailable(self) -> None:
        """Marca o imóvel como indisponível"""
        self.status = PropertyStatus.UNAVAILABLE
        self.updated_at = datetime.utcnow()
    
    def update_status(self, new_status: PropertyStatus) -> None:
        """Atualiza o status do imóvel"""
        self.status = new_status
        self.updated_at = datetime.utcnow()
    
    def is_available_for_rent(self) -> bool:
        """Verifica se o imóvel está disponível para aluguel"""
        return self.status == PropertyStatus.AVAILABLE
    
    def is_rented(self) -> bool:
        """Verifica se o imóvel está alugado"""
        return self.status == PropertyStatus.RENTED
