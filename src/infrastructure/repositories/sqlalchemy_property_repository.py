from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from ...domain.entities.property import Property, PropertyType, PropertyStatus
from ...domain.repositories.property_repository import PropertyRepository
from ...domain.value_objects.common import Money, Address
from ..database.models import PropertyModel
import json


class SQLAlchemyPropertyRepository(PropertyRepository):
    """Implementação SQLAlchemy do repositório de imóveis"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def save(self, property: Property) -> Property:
        """Salva um imóvel no banco de dados"""
        existing = self.db.query(PropertyModel).filter(PropertyModel.id == property.id).first()
        
        if existing:
            # Atualiza imóvel existente
            self._update_model_from_entity(existing, property)
        else:
            # Cria novo imóvel
            property_model = self._entity_to_model(property)
            self.db.add(property_model)
        
        self.db.commit()
        
        if not existing:
            # Refresh para obter dados atualizados do banco
            self.db.refresh(property_model if not existing else existing)
            return self._model_to_entity(property_model if not existing else existing)
        else:
            self.db.refresh(existing)
            return self._model_to_entity(existing)
    
    async def find_by_id(self, property_id: str) -> Optional[Property]:
        """Busca um imóvel pelo ID"""
        property_model = self.db.query(PropertyModel).filter(PropertyModel.id == property_id).first()
        if property_model:
            return self._model_to_entity(property_model)
        return None
    
    async def find_by_owner_id(self, owner_id: str) -> List[Property]:
        """Busca imóveis pelo ID do proprietário"""
        property_models = self.db.query(PropertyModel).filter(PropertyModel.owner_id == owner_id).all()
        return [self._model_to_entity(model) for model in property_models]
    
    async def find_available_properties(self, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis disponíveis para aluguel"""
        property_models = (self.db.query(PropertyModel)
                          .filter(PropertyModel.status == PropertyStatus.AVAILABLE.value)
                          .offset(offset)
                          .limit(limit)
                          .all())
        return [self._model_to_entity(model) for model in property_models]
    
    async def find_available_properties(self, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis disponíveis para aluguel"""
        property_models = (self.db.query(PropertyModel)
                          .filter(PropertyModel.status == PropertyStatus.AVAILABLE.value)
                          .offset(offset)
                          .limit(limit)
                          .all())
        return [self._model_to_entity(model) for model in property_models]
    
    async def find_all(self, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca todos os imóveis com paginação"""
        property_models = self.db.query(PropertyModel).offset(offset).limit(limit).all()
        return [self._model_to_entity(model) for model in property_models]
    
    async def delete(self, property_id: str) -> bool:
        """Remove um imóvel do banco de dados"""
        property_model = self.db.query(PropertyModel).filter(PropertyModel.id == property_id).first()
        if property_model:
            self.db.delete(property_model)
            self.db.commit()
            return True
        return False
    
    def _entity_to_model(self, property: Property) -> PropertyModel:
        """Converte entidade Property para modelo SQLAlchemy"""
        return PropertyModel(
            id=property.id,
            title=property.title,
            description=property.description,
            property_type=property.property_type.value,
            street=property.address.street,
            number=property.address.number,
            complement=property.address.complement,
            neighborhood=property.address.neighborhood,
            city=property.address.city,
            state=property.address.state,
            zip_code=property.address.zip_code,
            rent_price_amount=property.rent_price.amount,
            rent_price_currency=property.rent_price.currency,
            area_m2=property.area_m2,
            bedrooms=property.bedrooms,
            bathrooms=property.bathrooms,
            parking_spaces=property.parking_spaces,
            amenities=json.dumps(property.amenities) if property.amenities else None,
            images=json.dumps(property.images) if property.images else None,
            owner_id=property.owner_id,
            status=property.status.value,
            created_at=property.created_at,
            updated_at=property.updated_at
        )
    
    def _model_to_entity(self, model: PropertyModel) -> Property:
        """Converte modelo SQLAlchemy para entidade Property"""
        address = Address(
            street=model.street,
            number=model.number,
            complement=model.complement,
            neighborhood=model.neighborhood,
            city=model.city,
            state=model.state,
            zip_code=model.zip_code
        )
        
        rent_price = Money(
            amount=model.rent_price_amount,
            currency=model.rent_price_currency
        )
        
        amenities = json.loads(model.amenities) if model.amenities else []
        images = json.loads(model.images) if model.images else []
        
        # Cria a entidade Property
        property = Property(
            title=model.title,
            description=model.description,
            property_type=PropertyType(model.property_type),
            address=address,
            rent_price=rent_price,
            area_m2=model.area_m2,
            bedrooms=model.bedrooms,
            bathrooms=model.bathrooms,
            parking_spaces=model.parking_spaces,
            amenities=amenities,
            owner_id=model.owner_id,
            status=PropertyStatus(model.status),
            images=images
        )
        
        # Define atributos da BaseEntity
        property.id = model.id
        property.created_at = model.created_at
        property.updated_at = model.updated_at
        
        return property
    
    def _update_model_from_entity(self, model: PropertyModel, property: Property):
        """Atualiza modelo SQLAlchemy com dados da entidade"""
        model.title = property.title
        model.description = property.description
        model.property_type = property.property_type.value
        model.street = property.address.street
        model.number = property.address.number
        model.complement = property.address.complement
        model.neighborhood = property.address.neighborhood
        model.city = property.address.city
        model.state = property.address.state
        model.zip_code = property.address.zip_code
        model.rent_price_amount = property.rent_price.amount
        model.rent_price_currency = property.rent_price.currency
        model.area_m2 = property.area_m2
        model.bedrooms = property.bedrooms
        model.bathrooms = property.bathrooms
        model.parking_spaces = property.parking_spaces
        model.amenities = json.dumps(property.amenities) if property.amenities else None
        model.images = json.dumps(property.images) if property.images else None
        model.owner_id = property.owner_id
        model.status = property.status.value
        model.updated_at = property.updated_at
    
    async def find_by_type(self, property_type: PropertyType, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por tipo"""
        property_models = (self.db.query(PropertyModel)
                          .filter(PropertyModel.property_type == property_type.value)
                          .offset(offset)
                          .limit(limit)
                          .all())
        return [self._model_to_entity(model) for model in property_models]
    
    async def find_by_status(self, status: PropertyStatus, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por status"""
        property_models = (self.db.query(PropertyModel)
                          .filter(PropertyModel.status == status.value)
                          .offset(offset)
                          .limit(limit)
                          .all())
        return [self._model_to_entity(model) for model in property_models]
    
    async def find_by_city(self, city: str, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por cidade"""
        property_models = (self.db.query(PropertyModel)
                          .filter(PropertyModel.city.ilike(f"%{city}%"))
                          .offset(offset)
                          .limit(limit)
                          .all())
        return [self._model_to_entity(model) for model in property_models]
    
    async def find_by_price_range(self, min_price: float, max_price: float, 
                                 limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por faixa de preço"""
        property_models = (self.db.query(PropertyModel)
                          .filter(and_(
                              PropertyModel.rent_price_amount >= min_price,
                              PropertyModel.rent_price_amount <= max_price
                          ))
                          .offset(offset)
                          .limit(limit)
                          .all())
        return [self._model_to_entity(model) for model in property_models]
    
    async def search_properties(self, search_term: str, limit: int = 100, offset: int = 0) -> List[Property]:
        """Busca imóveis por termo de pesquisa"""
        property_models = (self.db.query(PropertyModel)
                          .filter(or_(
                              PropertyModel.title.ilike(f"%{search_term}%"),
                              PropertyModel.description.ilike(f"%{search_term}%"),
                              PropertyModel.neighborhood.ilike(f"%{search_term}%"),
                              PropertyModel.city.ilike(f"%{search_term}%")
                          ))
                          .offset(offset)
                          .limit(limit)
                          .all())
        return [self._model_to_entity(model) for model in property_models]
    
    async def update(self, property: Property) -> Property:
        """Atualiza um imóvel"""
        property_model = self.db.query(PropertyModel).filter(PropertyModel.id == property.id).first()
        if property_model:
            self._update_model_from_entity(property_model, property)
            self.db.commit()
            self.db.refresh(property_model)
            return self._model_to_entity(property_model)
        raise ValueError(f"Property with id {property.id} not found")
    
    async def count_by_owner(self, owner_id: str) -> int:
        """Conta quantos imóveis um proprietário possui"""
        return self.db.query(PropertyModel).filter(PropertyModel.owner_id == owner_id).count()
