from abc import ABC, abstractmethod
from typing import Optional, List

from ..entities.property import Property, PropertyType, PropertyStatus


class PropertyRepository(ABC):
    """Interface do repositório de imóveis"""
    
    @abstractmethod
    async def save(self, property: Property) -> Property:
        """Salva um imóvel no repositório"""
        pass
    
    @abstractmethod
    async def find_by_id(self, property_id: str) -> Optional[Property]:
        """Busca um imóvel pelo ID"""
        pass
    
    @abstractmethod
    async def find_by_owner_id(self, owner_id: str) -> List[Property]:
        """Busca todos os imóveis de um proprietário"""
        pass
    
    @abstractmethod
    async def find_available_properties(self, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis disponíveis para aluguel"""
        pass
    
    @abstractmethod
    async def find_by_type(self, property_type: PropertyType, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por tipo"""
        pass
    
    @abstractmethod
    async def find_by_status(self, status: PropertyStatus, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por status"""
        pass
    
    @abstractmethod
    async def find_by_city(self, city: str, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por cidade"""
        pass
    
    @abstractmethod
    async def find_by_price_range(self, min_price: float, max_price: float, 
                                 limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por faixa de preço"""
        pass
    
    @abstractmethod
    async def search_properties(self, search_term: str, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por termo de pesquisa"""
        pass
    
    @abstractmethod
    async def update(self, property: Property) -> Property:
        """Atualiza um imóvel"""
        pass
    
    @abstractmethod
    async def delete(self, property_id: str) -> bool:
        """Remove um imóvel"""
        pass
    
    @abstractmethod
    async def count_by_owner(self, owner_id: str) -> int:
        """Conta quantos imóveis um proprietário possui"""
        pass
