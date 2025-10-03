from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import date

from ..entities.rental import Rental, RentalStatus


class RentalRepository(ABC):
    """Interface do repositório de aluguéis"""
    
    @abstractmethod
    async def save(self, rental: Rental) -> Rental:
        """Salva um aluguel no repositório"""
        pass
    
    @abstractmethod
    async def find_by_id(self, rental_id: str) -> Optional[Rental]:
        """Busca um aluguel pelo ID"""
        pass
    
    @abstractmethod
    async def find_by_property_id(self, property_id: str) -> List[Rental]:
        """Busca todos os aluguéis de um imóvel"""
        pass
    
    @abstractmethod
    async def find_by_tenant_id(self, tenant_id: str) -> List[Rental]:
        """Busca todos os aluguéis de um inquilino"""
        pass
    
    @abstractmethod
    async def find_by_landlord_id(self, landlord_id: str) -> List[Rental]:
        """Busca todos os aluguéis de um proprietário"""
        pass
    
    @abstractmethod
    async def find_by_status(self, status: RentalStatus, limit: int = 100, offset: int = 0) -> List[Rental]:
        """Busca aluguéis por status"""
        pass
    
    @abstractmethod
    async def find_active_rental_for_property(self, property_id: str) -> Optional[Rental]:
        """Busca o aluguel ativo de um imóvel específico"""
        pass
    
    @abstractmethod
    async def find_active_rentals_for_tenant(self, tenant_id: str) -> List[Rental]:
        """Busca todos os aluguéis ativos de um inquilino"""
        pass
    
    @abstractmethod
    async def find_expiring_rentals(self, days_ahead: int = 30) -> List[Rental]:
        """Busca aluguéis que vão expirar nos próximos N dias"""
        pass
    
    @abstractmethod
    async def find_expired_rentals(self) -> List[Rental]:
        """Busca aluguéis expirados"""
        pass
    
    @abstractmethod
    async def update(self, rental: Rental) -> Rental:
        """Atualiza um aluguel"""
        pass
    
    @abstractmethod
    async def delete(self, rental_id: str) -> bool:
        """Remove um aluguel"""
        pass
    
    @abstractmethod
    async def exists_active_rental_for_property(self, property_id: str) -> bool:
        """Verifica se existe um aluguel ativo para o imóvel"""
        pass
