from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import date

from .auth import get_current_active_user
from ...application.use_cases.rental_use_cases import RentalUseCases
from ...application.dto.rental_dto import (
    CreateRentalDTO, UpdateRentalDTO, RentalResponseDTO
)
from ...domain.entities.user import User
from ...domain.entities.rental import RentalStatus
from ...infrastructure.database.connection import get_db
from ...infrastructure.repositories.sqlalchemy_rental_repository import SQLAlchemyRentalRepository
from ...infrastructure.repositories.sqlalchemy_property_repository import SQLAlchemyPropertyRepository
from ...domain.services.event_log_service import EventLogDomainService
from ...infrastructure.repositories.sqlalchemy_event_log_repository import SQLAlchemyEventLogRepository

router = APIRouter(prefix="/rentals", tags=["rentals"])


def get_rental_use_cases(db: Session = Depends(get_db)) -> RentalUseCases:
    """Factory para os use cases de aluguéis"""
    rental_repository = SQLAlchemyRentalRepository(db)
    property_repository = SQLAlchemyPropertyRepository(db)
    eventlog_repository = SQLAlchemyEventLogRepository(db)
    eventlog_service = EventLogDomainService(eventlog_repository)
    return RentalUseCases(rental_repository, property_repository, eventlog_service)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=RentalResponseDTO)
async def create_rental(
    rental_data: CreateRentalDTO,
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> RentalResponseDTO:
    """Cria um novo aluguel"""
    try:
        return await rental_use_cases.create_rental(rental_data, current_user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[RentalResponseDTO])
async def list_rentals(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Lista todos os aluguéis com paginação (admin apenas)"""
    # Por enquanto, retorna apenas os aluguéis do usuário
    # Em produção, verificaria se é admin para retornar todos
    return await rental_use_cases.get_user_rentals(current_user.id)


@router.get("/my-rentals", response_model=List[RentalResponseDTO])
async def get_my_rentals(
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Obtém aluguéis do usuário atual (como proprietário ou inquilino)"""
    return await rental_use_cases.get_user_rentals(current_user.id)


@router.get("/as-landlord", response_model=List[RentalResponseDTO])
async def get_rentals_as_landlord(
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Obtém aluguéis onde o usuário é proprietário"""
    return await rental_use_cases.get_rentals_by_landlord(current_user.id)


@router.get("/as-tenant", response_model=List[RentalResponseDTO])
async def get_rentals_as_tenant(
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Obtém aluguéis onde o usuário é inquilino"""
    return await rental_use_cases.get_rentals_by_tenant(current_user.id)


@router.get("/property/{property_id}", response_model=List[RentalResponseDTO])
async def get_rentals_by_property(
    property_id: str,
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Obtém aluguéis de um imóvel específico"""
    return await rental_use_cases.get_rentals_by_property(property_id)


@router.get("/active", response_model=List[RentalResponseDTO])
async def get_active_rentals(
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Obtém aluguéis ativos do usuário"""
    user_rentals = await rental_use_cases.get_user_rentals(current_user.id)
    return [rental for rental in user_rentals if rental.status == RentalStatus.ACTIVE]


@router.get("/ending-soon", response_model=List[RentalResponseDTO])
async def get_rentals_ending_soon(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Obtém aluguéis que terminam em breve"""
    all_ending_soon = await rental_use_cases.get_rentals_ending_soon(days)
    # Filtra apenas os do usuário atual
    return [rental for rental in all_ending_soon 
            if rental.landlord_id == current_user.id or rental.tenant_id == current_user.id]


@router.get("/expired", response_model=List[RentalResponseDTO])
async def get_expired_rentals(
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> List[RentalResponseDTO]:
    """Obtém aluguéis expirados do usuário"""
    all_expired = await rental_use_cases.get_expired_rentals()
    # Filtra apenas os do usuário atual
    return [rental for rental in all_expired 
            if rental.landlord_id == current_user.id or rental.tenant_id == current_user.id]


@router.get("/{rental_id}", response_model=RentalResponseDTO)
async def get_rental_by_id(
    rental_id: str,
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> RentalResponseDTO:
    """Obtém um aluguel pelo ID"""
    rental_dto = await rental_use_cases.get_rental_by_id(rental_id)
    if not rental_dto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rental not found"
        )
    
    # Verifica se o usuário tem acesso a este aluguel
    if rental_dto.landlord_id != current_user.id and rental_dto.tenant_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own rentals"
        )
    
    return rental_dto


@router.put("/{rental_id}", response_model=RentalResponseDTO)
async def update_rental(
    rental_id: str,
    rental_data: UpdateRentalDTO,
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> RentalResponseDTO:
    """Atualiza um aluguel"""
    try:
        updated_rental = await rental_use_cases.update_rental(rental_id, rental_data, current_user.id)
        if not updated_rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental not found"
            )
        return updated_rental
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{rental_id}/sign", response_model=RentalResponseDTO)
async def sign_rental_contract(
    rental_id: str,
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> RentalResponseDTO:
    """Assina o contrato de aluguel"""
    try:
        updated_rental = await rental_use_cases.sign_rental_contract(rental_id, current_user.id)
        if not updated_rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental not found"
            )
        return updated_rental
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{rental_id}/cancel", response_model=RentalResponseDTO)
async def cancel_rental(
    rental_id: str,
    reason: str = Query(..., description="Motivo do cancelamento"),
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> RentalResponseDTO:
    """Cancela um aluguel"""
    try:
        updated_rental = await rental_use_cases.cancel_rental(rental_id, reason, current_user.id)
        if not updated_rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental not found"
            )
        return updated_rental
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{rental_id}/complete", response_model=RentalResponseDTO)
async def complete_rental(
    rental_id: str,
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> RentalResponseDTO:
    """Finaliza um aluguel"""
    try:
        updated_rental = await rental_use_cases.complete_rental(rental_id, current_user.id)
        if not updated_rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental not found"
            )
        return updated_rental
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{rental_id}/extend", response_model=RentalResponseDTO)
async def extend_rental(
    rental_id: str,
    new_end_date: date = Query(..., description="Nova data de fim"),
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
) -> RentalResponseDTO:
    """Estende o período do aluguel"""
    try:
        updated_rental = await rental_use_cases.extend_rental(rental_id, new_end_date, current_user.id)
        if not updated_rental:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental not found"
            )
        return updated_rental
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{rental_id}")
async def delete_rental(
    rental_id: str,
    current_user: User = Depends(get_current_active_user),
    rental_use_cases: RentalUseCases = Depends(get_rental_use_cases)
):
    """Remove um aluguel"""
    try:
        success = await rental_use_cases.delete_rental(rental_id, current_user.id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rental not found"
            )
        return {"message": "Rental deleted successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
