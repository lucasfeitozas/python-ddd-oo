from typing import List, Optional
from ...domain.entities.property import Property, PropertyType, PropertyStatus
from ...domain.repositories.property_repository import PropertyRepository
from ...application.dto.property_dto import (
    CreatePropertyDTO, UpdatePropertyDTO, PropertyResponseDTO, PropertySearchDTO
)
from ...domain.value_objects.common import Money, Address
from datetime import datetime


class PropertyUseCases:
    """Casos de uso para imóveis"""
    
    def __init__(self, property_repository: PropertyRepository):
        self.property_repository = property_repository
    
    async def create_property(self, property_data: CreatePropertyDTO) -> PropertyResponseDTO:
        """Cria um novo imóvel"""
        # Cria objetos de valor
        address = Address(
            street=property_data.street,
            number=property_data.number,
            complement=property_data.complement,
            neighborhood=property_data.neighborhood,
            city=property_data.city,
            state=property_data.state,
            zip_code=property_data.zip_code
        )
        
        rent_price = Money(
            amount=property_data.rent_price_amount,
            currency=property_data.rent_price_currency or "BRL"
        )
        
        # Cria a entidade Property
        property = Property(
            title=property_data.title,
            description=property_data.description,
            property_type=property_data.property_type,
            address=address,
            rent_price=rent_price,
            area_m2=property_data.area_m2,
            bedrooms=property_data.bedrooms,
            bathrooms=property_data.bathrooms,
            parking_spaces=property_data.parking_spaces,
            amenities=property_data.amenities or [],
            owner_id=property_data.owner_id,
            status=PropertyStatus.AVAILABLE,
            images=property_data.images or []
        )
        
        # Salva no repositório
        saved_property = await self.property_repository.save(property)
        
        return self._entity_to_dto(saved_property)
    
    async def update_property(self, property_id: str, property_data: UpdatePropertyDTO) -> Optional[PropertyResponseDTO]:
        """Atualiza um imóvel existente"""
        property = await self.property_repository.find_by_id(property_id)
        if not property:
            return None
        
        # Atualiza apenas os campos fornecidos
        if property_data.title is not None:
            property.title = property_data.title
        
        if property_data.description is not None:
            property.description = property_data.description
        
        if property_data.rent_price_amount is not None:
            property.rent_price = Money(
                value=property_data.rent_price_amount,
                currency=property_data.rent_price_currency or property.rent_price.currency
            )
        
        if property_data.amenities is not None:
            property.amenities = property_data.amenities
        
        if property_data.images is not None:
            property.images = property_data.images
        
        # Atualiza endereço se fornecido
        if any([property_data.street, property_data.number, property_data.complement,
                property_data.neighborhood, property_data.city, property_data.state, 
                property_data.zip_code]):
            property.address = Address(
                street=property_data.street or property.address.street,
                number=property_data.number or property.address.number,
                complement=property_data.complement or property.address.complement,
                neighborhood=property_data.neighborhood or property.address.neighborhood,
                city=property_data.city or property.address.city,
                state=property_data.state or property.address.state,
                zip_code=property_data.zip_code or property.address.zip_code
            )
        
        property.updated_at = datetime.utcnow()
        
        updated_property = await self.property_repository.save(property)
        return self._entity_to_dto(updated_property)
    
    async def get_property_by_id(self, property_id: str) -> Optional[PropertyResponseDTO]:
        """Busca um imóvel pelo ID"""
        property = await self.property_repository.find_by_id(property_id)
        if property:
            return self._entity_to_dto(property)
        return None
    
    async def get_properties_by_owner(self, owner_id: str) -> List[PropertyResponseDTO]:
        """Busca imóveis pelo proprietário"""
        properties = await self.property_repository.find_by_owner_id(owner_id)
        return [self._entity_to_dto(prop) for prop in properties]
    
    async def search_properties(self, search_data: PropertySearchDTO) -> List[PropertyResponseDTO]:
        """Busca imóveis com filtros"""
        if search_data.search_term:
            # Se há termo de busca, usa search_properties
            properties = await self.property_repository.search_properties(
                search_data.search_term, limit=search_data.limit or 100, offset=search_data.offset or 0
            )
        else:
            # Senão, busca apenas disponíveis
            properties = await self.property_repository.find_available_properties(
                limit=search_data.limit or 100, offset=search_data.offset or 0
            )
        return [self._entity_to_dto(prop) for prop in properties]
    
    async def list_properties(self, limit: int = 100, offset: int = 0) -> List[PropertyResponseDTO]:
        """Lista todos os imóveis com paginação"""
        properties = await self.property_repository.find_all(limit=limit, offset=offset)
        return [self._entity_to_dto(prop) for prop in properties]
    
    async def change_property_status(self, property_id: str, new_status: PropertyStatus) -> Optional[PropertyResponseDTO]:
        """Altera o status de um imóvel"""
        property = await self.property_repository.find_by_id(property_id)
        if not property:
            return None
        
        property.update_status(new_status)
        updated_property = await self.property_repository.save(property)
        return self._entity_to_dto(updated_property)
    
    async def set_property_as_rented(self, property_id: str) -> Optional[PropertyResponseDTO]:
        """Marca um imóvel como alugado"""
        return await self.change_property_status(property_id, PropertyStatus.RENTED)
    
    async def set_property_as_available(self, property_id: str) -> Optional[PropertyResponseDTO]:
        """Marca um imóvel como disponível"""
        return await self.change_property_status(property_id, PropertyStatus.AVAILABLE)
    
    async def set_property_maintenance(self, property_id: str) -> Optional[PropertyResponseDTO]:
        """Marca um imóvel como em manutenção"""
        return await self.change_property_status(property_id, PropertyStatus.MAINTENANCE)
    
    async def delete_property(self, property_id: str) -> bool:
        """Remove um imóvel"""
        return await self.property_repository.delete(property_id)
    
    def _entity_to_dto(self, property: Property) -> PropertyResponseDTO:
        """Converte entidade Property para DTO de resposta"""
        return PropertyResponseDTO(
            id=property.id,
            title=property.title,
            description=property.description,
            property_type=property.property_type,
            street=property.address.street,
            number=property.address.number,
            complement=property.address.complement,
            neighborhood=property.address.neighborhood,
            city=property.address.city,
            state=property.address.state,
            zip_code=property.address.zip_code,
            rent_price_amount=property.rent_price.value,
            rent_price_currency=property.rent_price.currency,
            rent_price_formatted=str(property.rent_price),
            area_m2=property.area_m2,
            bedrooms=property.bedrooms,
            bathrooms=property.bathrooms,
            parking_spaces=property.parking_spaces,
            amenities=property.amenities,
            images=property.images,
            owner_id=property.owner_id,
            status=property.status,
            created_at=property.created_at,
            updated_at=property.updated_at
        )
