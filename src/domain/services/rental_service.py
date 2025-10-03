from typing import List
from datetime import date

from ..entities.property import Property
from ..entities.rental import Rental
from ..repositories.property_repository import PropertyRepository
from ..repositories.rental_repository import RentalRepository


class RentalDomainService:
    """Serviço de domínio para operações relacionadas a aluguéis"""
    
    def __init__(self, property_repository: PropertyRepository, rental_repository: RentalRepository):
        self.property_repository = property_repository
        self.rental_repository = rental_repository
    
    async def create_rental(self, property_id: str, tenant_id: str, start_date: date,
                           end_date: date, deposit_amount_value: float) -> Rental:
        """Cria um novo aluguel"""
        # Verifica se o imóvel existe
        property = await self.property_repository.find_by_id(property_id)
        if not property:
            raise ValueError("Imóvel não encontrado")
        
        # Verifica se o imóvel está disponível
        if not property.is_available_for_rent():
            raise ValueError("Imóvel não está disponível para aluguel")
        
        # Verifica se não existe um aluguel ativo para o imóvel
        active_rental = await self.rental_repository.find_active_rental_for_property(property_id)
        if active_rental:
            raise ValueError("Já existe um aluguel ativo para este imóvel")
        
        # Cria o aluguel
        from ..value_objects.common import Money
        deposit = Money(deposit_amount_value, property.rent_price.currency)
        
        rental = Rental(
            property_id=property_id,
            tenant_id=tenant_id,
            landlord_id=property.owner_id,
            start_date=start_date,
            end_date=end_date,
            monthly_rent=property.rent_price,
            deposit_amount=deposit
        )
        
        return await self.rental_repository.save(rental)
    
    async def approve_rental(self, rental_id: str) -> Rental:
        """Aprova um aluguel e marca o imóvel como alugado"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            raise ValueError("Aluguel não encontrado")
        
        property = await self.property_repository.find_by_id(rental.property_id)
        if not property:
            raise ValueError("Imóvel não encontrado")
        
        # Assina o contrato
        rental.sign_contract()
        
        # Marca o imóvel como alugado
        property.mark_as_rented()
        
        # Salva as alterações
        await self.rental_repository.update(rental)
        await self.property_repository.update(property)
        
        return rental
    
    async def cancel_rental(self, rental_id: str, reason: str) -> Rental:
        """Cancela um aluguel e libera o imóvel"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            raise ValueError("Aluguel não encontrado")
        
        property = await self.property_repository.find_by_id(rental.property_id)
        if not property:
            raise ValueError("Imóvel não encontrado")
        
        # Cancela o aluguel
        rental.cancel_rental(reason)
        
        # Marca o imóvel como disponível se estava alugado
        if property.is_rented():
            property.mark_as_available()
        
        # Salva as alterações
        await self.rental_repository.update(rental)
        await self.property_repository.update(property)
        
        return rental
    
    async def complete_rental(self, rental_id: str) -> Rental:
        """Finaliza um aluguel e libera o imóvel"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            raise ValueError("Aluguel não encontrado")
        
        property = await self.property_repository.find_by_id(rental.property_id)
        if not property:
            raise ValueError("Imóvel não encontrado")
        
        # Finaliza o aluguel
        rental.complete_rental()
        
        # Marca o imóvel como disponível
        property.mark_as_available()
        
        # Salva as alterações
        await self.rental_repository.update(rental)
        await self.property_repository.update(property)
        
        return rental
    
    async def check_rental_conflicts(self, property_id: str, start_date: date, end_date: date) -> bool:
        """Verifica se há conflitos de data para um aluguel"""
        # Busca aluguéis ativos ou pendentes para o imóvel
        property_rentals = await self.rental_repository.find_by_property_id(property_id)
        
        for rental in property_rentals:
            if rental.status.value in ['active', 'pending']:
                # Verifica sobreposição de datas
                if (start_date <= rental.end_date and end_date >= rental.start_date):
                    return True
        
        return False
    
    async def get_expiring_rentals(self, days_ahead: int = 30) -> List[Rental]:
        """Busca aluguéis que vão expirar nos próximos dias"""
        return await self.rental_repository.find_expiring_rentals(days_ahead)
    
    async def process_expired_rentals(self) -> List[Rental]:
        """Processa aluguéis expirados automaticamente"""
        expired_rentals = await self.rental_repository.find_expired_rentals()
        processed_rentals = []
        
        for rental in expired_rentals:
            try:
                completed_rental = await self.complete_rental(rental.id)
                processed_rentals.append(completed_rental)
            except Exception as e:
                # Log do erro, mas continua processando outros aluguéis
                print(f"Erro ao processar aluguel expirado {rental.id}: {e}")
        
        return processed_rentals
