from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import date

from ...domain.entities.rental import Rental, RentalStatus
from ...domain.repositories.rental_repository import RentalRepository
from ...domain.value_objects.common import Money
from ..database.models import RentalModel


class SQLAlchemyRentalRepository(RentalRepository):
    """Implementação SQLAlchemy do repositório de aluguéis"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def save(self, rental: Rental) -> Rental:
        """Salva um aluguel no banco de dados"""
        existing = None
        # Em entidades dataclass, id pode não existir na criação
        if hasattr(rental, 'id') and getattr(rental, 'id'):
            existing = self.db.query(RentalModel).filter(RentalModel.id == rental.id).first()
        
        if existing:
            # Atualiza aluguel existente
            self._update_model_from_entity(existing, rental)
        else:
            # Cria novo aluguel
            rental_model = self._entity_to_model(rental)
            self.db.add(rental_model)
        
        self.db.commit()
        
        if not existing:
            # Refresh para obter dados atualizados do banco
            self.db.refresh(rental_model if not existing else existing)
            return self._model_to_entity(rental_model if not existing else existing)
        else:
            self.db.refresh(existing)
            return self._model_to_entity(existing)
    
    async def find_by_id(self, rental_id: str) -> Optional[Rental]:
        """Busca um aluguel pelo ID"""
        rental_model = self.db.query(RentalModel).filter(RentalModel.id == rental_id).first()
        if rental_model:
            return self._model_to_entity(rental_model)
        return None
    
    async def find_by_property_id(self, property_id: str) -> List[Rental]:
        """Busca aluguéis pelo ID do imóvel"""
        rental_models = self.db.query(RentalModel).filter(RentalModel.property_id == property_id).all()
        return [self._model_to_entity(model) for model in rental_models]
    
    async def find_by_tenant_id(self, tenant_id: str) -> List[Rental]:
        """Busca aluguéis pelo ID do inquilino"""
        rental_models = self.db.query(RentalModel).filter(RentalModel.tenant_id == tenant_id).all()
        return [self._model_to_entity(model) for model in rental_models]
    
    async def find_by_landlord_id(self, landlord_id: str) -> List[Rental]:
        """Busca aluguéis pelo ID do proprietário"""
        rental_models = self.db.query(RentalModel).filter(RentalModel.landlord_id == landlord_id).all()
        return [self._model_to_entity(model) for model in rental_models]
    
    async def find_active_rentals(self) -> List[Rental]:
        """Busca aluguéis ativos"""
        rental_models = self.db.query(RentalModel).filter(RentalModel.status == RentalStatus.ACTIVE.value).all()
        return [self._model_to_entity(model) for model in rental_models]

    async def find_by_status(self, status: RentalStatus) -> List[Rental]:
        """Busca aluguéis por status"""
        rental_models = self.db.query(RentalModel).filter(RentalModel.status == status.value).all()
        return [self._model_to_entity(model) for model in rental_models]

    async def find_active_rental_for_property(self, property_id: str) -> Optional[Rental]:
        """Busca o aluguel ativo de um imóvel específico"""
        rental_model = (
            self.db.query(RentalModel)
            .filter(
                and_(
                    RentalModel.property_id == property_id,
                    RentalModel.status == RentalStatus.ACTIVE.value,
                )
            )
            .first()
        )
        return self._model_to_entity(rental_model) if rental_model else None

    async def exists_active_rental_for_property(self, property_id: str) -> bool:
        """Verifica se existe um aluguel ativo para o imóvel"""
        rental_model = (
            self.db.query(RentalModel)
            .filter(
                and_(
                    RentalModel.property_id == property_id,
                    RentalModel.status == RentalStatus.ACTIVE.value,
                )
            )
            .first()
        )
        return rental_model is not None
    
    async def find_expired_rentals(self) -> List[Rental]:
        """Busca aluguéis que expiraram"""
        today = date.today()
        rental_models = self.db.query(RentalModel).filter(
            and_(
                RentalModel.status == RentalStatus.ACTIVE.value,
                RentalModel.end_date < today
            )
        ).all()
        return [self._model_to_entity(model) for model in rental_models]
    
    async def find_rentals_ending_soon(self, days: int = 30) -> List[Rental]:
        """Busca aluguéis que terminam em breve"""
        from datetime import timedelta
        future_date = date.today() + timedelta(days=days)
        
        rental_models = self.db.query(RentalModel).filter(
            and_(
                RentalModel.status == RentalStatus.ACTIVE.value,
                RentalModel.end_date <= future_date,
                RentalModel.end_date >= date.today()
            )
        ).all()
        return [self._model_to_entity(model) for model in rental_models]

    async def find_active_rentals_for_tenant(self, tenant_id: str) -> List[Rental]:
        """Busca todos os aluguéis ativos de um inquilino"""
        rental_models = (
            self.db.query(RentalModel)
            .filter(
                and_(
                    RentalModel.tenant_id == tenant_id,
                    RentalModel.status == RentalStatus.ACTIVE.value,
                )
            )
            .all()
        )
        return [self._model_to_entity(model) for model in rental_models]

    async def find_expiring_rentals(self, days_ahead: int = 30) -> List[Rental]:
        """Busca aluguéis que vão expirar nos próximos N dias"""
        from datetime import timedelta
        future_date = date.today() + timedelta(days=days_ahead)
        rental_models = (
            self.db.query(RentalModel)
            .filter(
                and_(
                    RentalModel.status == RentalStatus.ACTIVE.value,
                    RentalModel.end_date <= future_date,
                    RentalModel.end_date >= date.today(),
                )
            )
            .all()
        )
        return [self._model_to_entity(model) for model in rental_models]
    
    async def check_property_availability(self, property_id: str, start_date: date, end_date: date, exclude_rental_id: Optional[str] = None) -> bool:
        """Verifica se um imóvel está disponível em um período"""
        query = self.db.query(RentalModel).filter(
            and_(
                RentalModel.property_id == property_id,
                RentalModel.status.in_([RentalStatus.PENDING.value, RentalStatus.ACTIVE.value]),
                or_(
                    # Novo período começa antes do existente terminar
                    and_(RentalModel.start_date <= start_date, RentalModel.end_date > start_date),
                    # Novo período termina depois do existente começar
                    and_(RentalModel.start_date < end_date, RentalModel.end_date >= end_date),
                    # Novo período engloba o existente
                    and_(RentalModel.start_date >= start_date, RentalModel.end_date <= end_date)
                )
            )
        )
        
        if exclude_rental_id:
            query = query.filter(RentalModel.id != exclude_rental_id)
        
        conflicting_rental = query.first()
        return conflicting_rental is None
    
    async def find_all(self, limit: int = 100, offset: int = 0) -> List[Rental]:
        """Busca todos os aluguéis com paginação"""
        rental_models = self.db.query(RentalModel).offset(offset).limit(limit).all()
        return [self._model_to_entity(model) for model in rental_models]
    
    async def delete(self, rental_id: str) -> bool:
        """Remove um aluguel do banco de dados"""
        rental_model = self.db.query(RentalModel).filter(RentalModel.id == rental_id).first()
        if rental_model:
            self.db.delete(rental_model)
            self.db.commit()
            return True
        return False

    async def update(self, rental: Rental) -> Rental:
        """Atualiza um aluguel existente (proxy para save)"""
        return await self.save(rental)
    
    def _entity_to_model(self, rental: Rental) -> RentalModel:
        """Converte entidade Rental para modelo SQLAlchemy"""
        return RentalModel(
            # Deixe o banco gerar o id via default
            property_id=rental.property_id,
            tenant_id=rental.tenant_id,
            landlord_id=rental.landlord_id,
            start_date=rental.start_date,
            end_date=rental.end_date,
            monthly_rent_amount=rental.monthly_rent.amount,
            monthly_rent_currency=rental.monthly_rent.currency,
            deposit_amount=rental.deposit_amount.amount,
            deposit_currency=rental.deposit_amount.currency,
            status=rental.status.value,
            contract_signed_at=rental.contract_signed_at,
            cancelled_at=rental.cancelled_at,
            cancellation_reason=rental.cancellation_reason,
        )
    
    def _model_to_entity(self, model: RentalModel) -> Rental:
        """Converte modelo SQLAlchemy para entidade Rental"""
        monthly_rent = Money(
            amount=(model.monthly_rent_amount / 100),
            currency=model.monthly_rent_currency
        )
        
        deposit_amount = Money(
            amount=(model.deposit_amount / 100),
            currency=model.deposit_currency
        )
        
        # Cria a entidade Rental
        rental = Rental(
            property_id=model.property_id,
            tenant_id=model.tenant_id,
            landlord_id=model.landlord_id,
            start_date=model.start_date.date() if hasattr(model.start_date, 'date') else model.start_date,
            end_date=model.end_date.date() if hasattr(model.end_date, 'date') else model.end_date,
            monthly_rent=monthly_rent,
            deposit_amount=deposit_amount,
            status=RentalStatus(model.status),
            contract_signed_at=model.contract_signed_at,
            cancelled_at=model.cancelled_at,
            cancellation_reason=model.cancellation_reason
        )
        
        # Define atributos da BaseEntity
        rental.id = model.id
        rental.created_at = model.created_at
        rental.updated_at = model.updated_at
        
        return rental
    
    def _update_model_from_entity(self, model: RentalModel, rental: Rental):
        """Atualiza modelo SQLAlchemy com dados da entidade"""
        model.property_id = rental.property_id
        model.tenant_id = rental.tenant_id
        model.landlord_id = rental.landlord_id
        model.start_date = rental.start_date
        model.end_date = rental.end_date
        model.monthly_rent_amount = rental.monthly_rent.amount
        model.monthly_rent_currency = rental.monthly_rent.currency
        model.deposit_amount = rental.deposit_amount.amount
        model.deposit_currency = rental.deposit_amount.currency
        model.status = rental.status.value
        model.contract_signed_at = rental.contract_signed_at
        model.cancelled_at = rental.cancelled_at
        model.cancellation_reason = rental.cancellation_reason
        # updated_at é gerenciado pelo banco via onupdate
