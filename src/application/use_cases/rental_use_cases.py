from typing import List, Optional
from datetime import date, datetime
from ...domain.entities.rental import Rental, RentalStatus
from ...domain.entities.property import PropertyStatus
from ...domain.repositories.rental_repository import RentalRepository
from ...domain.repositories.property_repository import PropertyRepository
from ...application.dto.rental_dto import (
    CreateRentalDTO, UpdateRentalDTO, RentalResponseDTO
)
from ...domain.value_objects.common import Money
from ...domain.services.event_log_service import EventLogDomainService
from ...domain.entities.event_log import EventAction


class RentalUseCases:
    """Casos de uso para aluguéis"""
    
    def __init__(self, rental_repository: RentalRepository, property_repository: PropertyRepository, event_log: Optional[EventLogDomainService] = None):
        self.rental_repository = rental_repository
        self.property_repository = property_repository
        self.event_log = event_log
    
    async def create_rental(self, rental_data: CreateRentalDTO, landlord_id: str) -> RentalResponseDTO:
        """Cria um novo aluguel"""
        # Verifica se o imóvel existe e pertence ao proprietário
        property = await self.property_repository.find_by_id(rental_data.property_id)
        if not property:
            raise ValueError("Imóvel não encontrado")
        
        if property.owner_id != landlord_id:
            raise ValueError("Você só pode alugar seus próprios imóveis")
        
        if property.status != PropertyStatus.AVAILABLE:
            raise ValueError("Imóvel não está disponível para aluguel")
        
        # Verifica disponibilidade do imóvel no período
        is_available = await self.rental_repository.check_property_availability(
            rental_data.property_id, 
            rental_data.start_date, 
            rental_data.end_date
        )
        
        if not is_available:
            raise ValueError("Imóvel já está alugado no período informado")
        
        # Cria objetos de valor
        # DTO fornece valores em centavos; Money espera unidades.
        monthly_rent = Money(
            amount=rental_data.monthly_rent_amount / 100,
            currency=rental_data.monthly_rent_currency or "BRL"
        )
        
        deposit_amount = Money(
            amount=rental_data.deposit_amount / 100,
            currency=rental_data.deposit_currency or "BRL"
        )
        
        # Cria a entidade Rental
        rental = Rental(
            property_id=rental_data.property_id,
            tenant_id=rental_data.tenant_id,
            landlord_id=landlord_id,
            start_date=rental_data.start_date,
            end_date=rental_data.end_date,
            monthly_rent=monthly_rent,
            deposit_amount=deposit_amount,
            status=RentalStatus.PENDING
        )
        
        # Salva no repositório
        saved_rental = await self.rental_repository.save(rental)
        
        # Log de evento
        if self.event_log:
            await self.event_log.log_event(
                source="api",
                action=EventAction.CREATE,
                entity_type="rental",
                entity_id=saved_rental.id,
                actor_user_id=landlord_id,
                description="Rental created",
                changes=None,
                metadata={
                    "property_id": saved_rental.property_id,
                    "tenant_id": saved_rental.tenant_id,
                },
            )
        
        return self._entity_to_dto(saved_rental)
    
    async def update_rental(self, rental_id: str, rental_data: UpdateRentalDTO, user_id: str) -> Optional[RentalResponseDTO]:
        """Atualiza um aluguel existente"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            return None
        
        # Verifica se o usuário é o proprietário ou inquilino
        if rental.landlord_id != user_id and rental.tenant_id != user_id:
            raise ValueError("Você só pode atualizar seus próprios aluguéis")
        
        # Atualiza apenas os campos fornecidos
        changes = {}
        if rental_data.end_date is not None:
            if rental_data.end_date <= rental.start_date:
                raise ValueError("Data de fim deve ser posterior à data de início")
            rental.end_date = rental_data.end_date
            changes["end_date"] = rental_data.end_date.isoformat()
        
        if rental_data.monthly_rent_amount is not None and rental.landlord_id == user_id:
            # Apenas o proprietário pode alterar o valor
            rental.monthly_rent = Money(
                value=rental_data.monthly_rent_amount,
                currency=rental_data.monthly_rent_currency or rental.monthly_rent.currency
            )
            changes["monthly_rent_amount"] = rental_data.monthly_rent_amount
            if rental_data.monthly_rent_currency is not None:
                changes["monthly_rent_currency"] = rental_data.monthly_rent_currency
        
        rental.updated_at = datetime.utcnow()
        
        updated_rental = await self.rental_repository.save(rental)
        
        # Log de evento
        if self.event_log:
            await self.event_log.log_event(
                source="api",
                action=EventAction.UPDATE,
                entity_type="rental",
                entity_id=rental.id,
                actor_user_id=user_id,
                description="Rental updated",
                changes=changes or None,
                metadata=None,
            )
        return self._entity_to_dto(updated_rental)
    
    async def get_rental_by_id(self, rental_id: str) -> Optional[RentalResponseDTO]:
        """Busca um aluguel pelo ID"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if rental:
            return self._entity_to_dto(rental)
        return None
    
    async def get_rentals_by_property(self, property_id: str) -> List[RentalResponseDTO]:
        """Busca aluguéis por imóvel"""
        rentals = await self.rental_repository.find_by_property_id(property_id)
        return [self._entity_to_dto(rental) for rental in rentals]
    
    async def get_rentals_by_tenant(self, tenant_id: str) -> List[RentalResponseDTO]:
        """Busca aluguéis por inquilino"""
        rentals = await self.rental_repository.find_by_tenant_id(tenant_id)
        return [self._entity_to_dto(rental) for rental in rentals]
    
    async def get_rentals_by_landlord(self, landlord_id: str) -> List[RentalResponseDTO]:
        """Busca aluguéis por proprietário"""
        rentals = await self.rental_repository.find_by_landlord_id(landlord_id)
        return [self._entity_to_dto(rental) for rental in rentals]
    
    async def get_user_rentals(self, user_id: str) -> List[RentalResponseDTO]:
        """Busca todos os aluguéis do usuário (como proprietário ou inquilino)"""
        tenant_rentals = await self.rental_repository.find_by_tenant_id(user_id)
        landlord_rentals = await self.rental_repository.find_by_landlord_id(user_id)
        
        all_rentals = tenant_rentals + landlord_rentals
        # Remove duplicatas se houver
        unique_rentals = {rental.id: rental for rental in all_rentals}.values()
        
        return [self._entity_to_dto(rental) for rental in unique_rentals]
    
    async def sign_rental_contract(self, rental_id: str, user_id: str) -> Optional[RentalResponseDTO]:
        """Assina o contrato de aluguel"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            return None
        
        # Verifica se o usuário é o proprietário
        if rental.landlord_id != user_id:
            raise ValueError("Apenas o proprietário pode assinar o contrato")
        
        try:
            rental.sign_contract()
            
            # Marca o imóvel como alugado
            property = await self.property_repository.find_by_id(rental.property_id)
            if property:
                property.update_status(PropertyStatus.RENTED)
                await self.property_repository.save(property)
            
            updated_rental = await self.rental_repository.save(rental)
            
            # Log de evento
            if self.event_log:
                await self.event_log.log_event(
                    source="api",
                    action=EventAction.ACTIVATE,
                    entity_type="rental",
                    entity_id=rental.id,
                    actor_user_id=user_id,
                    description="Rental contract signed",
                    changes={"status": RentalStatus.ACTIVE.name},
                    metadata=None,
                )
            return self._entity_to_dto(updated_rental)
        except ValueError as e:
            raise e
    
    async def cancel_rental(self, rental_id: str, reason: str, user_id: str) -> Optional[RentalResponseDTO]:
        """Cancela um aluguel"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            return None
        
        # Verifica se o usuário é o proprietário ou inquilino
        if rental.landlord_id != user_id and rental.tenant_id != user_id:
            raise ValueError("Você só pode cancelar seus próprios aluguéis")
        
        try:
            rental.cancel_rental(reason)
            
            # Marca o imóvel como disponível
            property = await self.property_repository.find_by_id(rental.property_id)
            if property:
                property.update_status(PropertyStatus.AVAILABLE)
                await self.property_repository.save(property)
            
            updated_rental = await self.rental_repository.save(rental)
            
            # Log de evento
            if self.event_log:
                await self.event_log.log_event(
                    source="api",
                    action=EventAction.DEACTIVATE,
                    entity_type="rental",
                    entity_id=rental.id,
                    actor_user_id=user_id,
                    description="Rental cancelled",
                    changes={"status": RentalStatus.CANCELLED.name},
                    metadata={"reason": reason},
                )
            return self._entity_to_dto(updated_rental)
        except ValueError as e:
            raise e
    
    async def complete_rental(self, rental_id: str, user_id: str) -> Optional[RentalResponseDTO]:
        """Finaliza um aluguel"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            return None
        
        # Verifica se o usuário é o proprietário
        if rental.landlord_id != user_id:
            raise ValueError("Apenas o proprietário pode finalizar o aluguel")
        
        try:
            rental.complete_rental()
            
            # Marca o imóvel como disponível
            property = await self.property_repository.find_by_id(rental.property_id)
            if property:
                property.update_status(PropertyStatus.AVAILABLE)
                await self.property_repository.save(property)
            
            updated_rental = await self.rental_repository.save(rental)
            
            # Log de evento
            if self.event_log:
                await self.event_log.log_event(
                    source="api",
                    action=EventAction.DEACTIVATE,
                    entity_type="rental",
                    entity_id=rental.id,
                    actor_user_id=user_id,
                    description="Rental completed",
                    changes={"status": RentalStatus.COMPLETED.name},
                    metadata=None,
                )
            return self._entity_to_dto(updated_rental)
        except ValueError as e:
            raise e
    
    async def extend_rental(self, rental_id: str, new_end_date: date, user_id: str) -> Optional[RentalResponseDTO]:
        """Estende o período do aluguel"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            return None
        
        # Verifica se o usuário é o proprietário
        if rental.landlord_id != user_id:
            raise ValueError("Apenas o proprietário pode estender o aluguel")
        
        # Verifica disponibilidade no novo período
        is_available = await self.rental_repository.check_property_availability(
            rental.property_id, 
            rental.end_date, 
            new_end_date,
            exclude_rental_id=rental_id
        )
        
        if not is_available:
            raise ValueError("Imóvel não está disponível no período de extensão")
        
        try:
            rental.extend_rental(new_end_date)
            updated_rental = await self.rental_repository.save(rental)
            
            # Log de evento
            if self.event_log:
                await self.event_log.log_event(
                    source="api",
                    action=EventAction.UPDATE,
                    entity_type="rental",
                    entity_id=rental.id,
                    actor_user_id=user_id,
                    description="Rental extended",
                    changes={"end_date": new_end_date.isoformat()},
                    metadata=None,
                )
            return self._entity_to_dto(updated_rental)
        except ValueError as e:
            raise e
    
    async def get_active_rentals(self) -> List[RentalResponseDTO]:
        """Busca aluguéis ativos"""
        rentals = await self.rental_repository.find_active_rentals()
        return [self._entity_to_dto(rental) for rental in rentals]
    
    async def get_expired_rentals(self) -> List[RentalResponseDTO]:
        """Busca aluguéis expirados"""
        rentals = await self.rental_repository.find_expired_rentals()
        return [self._entity_to_dto(rental) for rental in rentals]
    
    async def get_rentals_ending_soon(self, days: int = 30) -> List[RentalResponseDTO]:
        """Busca aluguéis que terminam em breve"""
        rentals = await self.rental_repository.find_rentals_ending_soon(days)
        return [self._entity_to_dto(rental) for rental in rentals]
    
    async def list_rentals(self, limit: int = 100, offset: int = 0) -> List[RentalResponseDTO]:
        """Lista todos os aluguéis com paginação"""
        rentals = await self.rental_repository.find_all(limit=limit, offset=offset)
        return [self._entity_to_dto(rental) for rental in rentals]
    
    async def delete_rental(self, rental_id: str, user_id: str) -> bool:
        """Remove um aluguel"""
        rental = await self.rental_repository.find_by_id(rental_id)
        if not rental:
            return False
        
        # Verifica se o usuário é o proprietário
        if rental.landlord_id != user_id:
            raise ValueError("Apenas o proprietário pode remover o aluguel")
        
        # Só permite remover se estiver pendente ou cancelado
        if rental.status not in [RentalStatus.PENDING, RentalStatus.CANCELLED]:
            raise ValueError("Só é possível remover aluguéis pendentes ou cancelados")
        
        success = await self.rental_repository.delete(rental_id)
        if success and self.event_log:
            await self.event_log.log_event(
                source="api",
                action=EventAction.DELETE,
                entity_type="rental",
                entity_id=rental_id,
                actor_user_id=user_id,
                description="Rental deleted",
                changes=None,
                metadata={"property_id": rental.property_id},
            )
        return success
    
    def _entity_to_dto(self, rental: Rental) -> RentalResponseDTO:
        """Converte entidade Rental para DTO de resposta"""
        return RentalResponseDTO(
            id=rental.id,
            property_id=rental.property_id,
            tenant_id=rental.tenant_id,
            landlord_id=rental.landlord_id,
            start_date=rental.start_date,
            end_date=rental.end_date,
            monthly_rent_amount=rental.monthly_rent.value,
            monthly_rent_currency=rental.monthly_rent.currency,
            monthly_rent_formatted=rental.monthly_rent.formatted(),
            deposit_amount=rental.deposit_amount.value,
            deposit_currency=rental.deposit_amount.currency,
            deposit_formatted=rental.deposit_amount.formatted(),
            total_contract_value=rental.total_contract_value().value,
            total_contract_formatted=rental.total_contract_value().formatted(),
            status=rental.status,
            contract_signed_at=rental.contract_signed_at,
            cancelled_at=rental.cancelled_at,
            cancellation_reason=rental.cancellation_reason,
            days_remaining=rental.days_remaining(),
            is_expired=rental.is_expired(),
            created_at=rental.created_at,
            updated_at=rental.updated_at
        )
