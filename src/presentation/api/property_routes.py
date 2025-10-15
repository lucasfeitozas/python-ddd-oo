from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from .auth import get_current_active_user
from ...application.use_cases.property_use_cases import PropertyUseCases
from ...application.dto.property_dto import (
    CreatePropertyDTO, UpdatePropertyDTO, PropertyResponseDTO, PropertySearchDTO
)
from ...domain.entities.user import User
from ...domain.entities.property import PropertyType, PropertyStatus
from ...infrastructure.database.connection import get_db
from ...infrastructure.repositories.sqlalchemy_property_repository import SQLAlchemyPropertyRepository
from ...domain.services.event_log_service import EventLogDomainService
from ...infrastructure.repositories.sqlalchemy_event_log_repository import SQLAlchemyEventLogRepository

router = APIRouter(prefix="/properties", tags=["properties"])


def get_property_use_cases(db: Session = Depends(get_db)) -> PropertyUseCases:
    """Factory para os use cases de imóveis"""
    property_repository = SQLAlchemyPropertyRepository(db)
    eventlog_repository = SQLAlchemyEventLogRepository(db)
    eventlog_service = EventLogDomainService(eventlog_repository)
    return PropertyUseCases(property_repository, eventlog_service)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PropertyResponseDTO)
async def create_property(
    property_data: CreatePropertyDTO,
    current_user: User = Depends(get_current_active_user),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> PropertyResponseDTO:
    """Cria um novo imóvel"""
    try:
        # Define o proprietário como o usuário atual
        property_data.owner_id = current_user.id
        return await property_use_cases.create_property(property_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[PropertyResponseDTO])
async def list_properties(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> List[PropertyResponseDTO]:
    """Lista todos os imóveis com paginação"""
    return await property_use_cases.list_properties(limit=limit, offset=offset)


@router.get("/search", response_model=List[PropertyResponseDTO])
async def search_properties(
    city: Optional[str] = Query(None, description="Cidade"),
    property_type: Optional[PropertyType] = Query(None, description="Tipo de imóvel"),
    min_price: Optional[int] = Query(None, ge=0, description="Preço mínimo em centavos"),
    max_price: Optional[int] = Query(None, ge=0, description="Preço máximo em centavos"),
    min_bedrooms: Optional[int] = Query(None, ge=0, description="Número mínimo de quartos"),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> List[PropertyResponseDTO]:
    """Busca imóveis com filtros"""
    search_data = PropertySearchDTO(
        city=city,
        property_type=property_type,
        min_price=min_price,
        max_price=max_price,
        min_bedrooms=min_bedrooms
    )
    return await property_use_cases.search_properties(search_data)


@router.get("/my-properties", response_model=List[PropertyResponseDTO])
async def get_my_properties(
    current_user: User = Depends(get_current_active_user),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> List[PropertyResponseDTO]:
    """Obtém imóveis do usuário atual"""
    return await property_use_cases.get_properties_by_owner(current_user.id)


@router.get("/{property_id}", response_model=PropertyResponseDTO)
async def get_property_by_id(
    property_id: str,
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> PropertyResponseDTO:
    """Obtém um imóvel pelo ID"""
    property_dto = await property_use_cases.get_property_by_id(property_id)
    if not property_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    return property_dto


@router.put("/{property_id}", response_model=PropertyResponseDTO)
async def update_property(
    property_id: str,
    property_data: UpdatePropertyDTO,
    current_user: User = Depends(get_current_active_user),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> PropertyResponseDTO:
    """Atualiza um imóvel"""
    # Verifica se o imóvel existe e pertence ao usuário
    property_dto = await property_use_cases.get_property_by_id(property_id)
    if not property_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    if property_dto.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own properties"
        )
    
    try:
        updated_property = await property_use_cases.update_property(property_id, property_data)
        if not updated_property:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Property not found"
            )
        return updated_property
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{property_id}/rent", response_model=PropertyResponseDTO)
async def set_property_as_rented(
    property_id: str,
    current_user: User = Depends(get_current_active_user),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> PropertyResponseDTO:
    """Marca um imóvel como alugado"""
    # Verifica se o imóvel pertence ao usuário
    property_dto = await property_use_cases.get_property_by_id(property_id)
    if not property_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    if property_dto.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only manage your own properties"
        )
    
    updated_property = await property_use_cases.set_property_as_rented(property_id)
    if not updated_property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    return updated_property


@router.post("/{property_id}/available", response_model=PropertyResponseDTO)
async def set_property_as_available(
    property_id: str,
    current_user: User = Depends(get_current_active_user),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> PropertyResponseDTO:
    """Marca um imóvel como disponível"""
    # Verifica se o imóvel pertence ao usuário
    property_dto = await property_use_cases.get_property_by_id(property_id)
    if not property_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    if property_dto.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only manage your own properties"
        )
    
    updated_property = await property_use_cases.set_property_as_available(property_id)
    if not updated_property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    return updated_property


@router.post("/{property_id}/maintenance", response_model=PropertyResponseDTO)
async def set_property_maintenance(
    property_id: str,
    current_user: User = Depends(get_current_active_user),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
) -> PropertyResponseDTO:
    """Marca um imóvel como em manutenção"""
    # Verifica se o imóvel pertence ao usuário
    property_dto = await property_use_cases.get_property_by_id(property_id)
    if not property_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    if property_dto.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only manage your own properties"
        )
    
    updated_property = await property_use_cases.set_property_maintenance(property_id)
    if not updated_property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    return updated_property


@router.delete("/{property_id}")
async def delete_property(
    property_id: str,
    current_user: User = Depends(get_current_active_user),
    property_use_cases: PropertyUseCases = Depends(get_property_use_cases)
):
    """Remove um imóvel"""
    # Verifica se o imóvel pertence ao usuário
    property_dto = await property_use_cases.get_property_by_id(property_id)
    if not property_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    if property_dto.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own properties"
        )
    
    success = await property_use_cases.delete_property(property_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    return {"message": "Property deleted successfully"}
