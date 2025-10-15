from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
import json

from ...domain.entities.event_log import EventLog, EventAction
from ...domain.repositories.event_log_repository import EventLogRepository
from ..database.models import EventLogModel


class SQLAlchemyEventLogRepository(EventLogRepository):
    """Implementação do repositório de EventLog usando SQLAlchemy"""

    def __init__(self, session: Session):
        self.session = session

    async def record(self, event: EventLog) -> EventLog:
        """Persiste um evento no banco de dados"""
        model = EventLogModel(
            source=event.source,
            action=event.action.value if isinstance(event.action, EventAction) else str(event.action),
            entity_type=event.entity_type,
            entity_id=event.entity_id,
            actor_user_id=event.actor_user_id,
            description=event.description,
            changes=json.dumps(event.changes) if event.changes is not None else None,
            metadata_json=json.dumps(event.metadata) if event.metadata is not None else None,
            request_id=event.request_id,
        )

        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)

        return self._model_to_entity(model)

    async def filter_events(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        action: Optional[EventAction] = None,
        actor_user_id: Optional[str] = None,
        source: Optional[str] = None,
        description_query: Optional[str] = None,
        from_datetime: Optional[datetime] = None,
        to_datetime: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[EventLog]:
        """Consulta eventos aplicando filtros e paginação"""
        query = self.session.query(EventLogModel)

        conditions = []
        if entity_type:
            conditions.append(EventLogModel.entity_type == entity_type)
        if entity_id:
            conditions.append(EventLogModel.entity_id == entity_id)
        if action:
            action_value = action.value if isinstance(action, EventAction) else str(action)
            conditions.append(EventLogModel.action == action_value)
        if actor_user_id:
            conditions.append(EventLogModel.actor_user_id == actor_user_id)
        if source:
            conditions.append(EventLogModel.source == source)
        if description_query:
            conditions.append(EventLogModel.description.ilike(f"%{description_query}%"))
        if from_datetime:
            conditions.append(EventLogModel.created_at >= from_datetime)
        if to_datetime:
            conditions.append(EventLogModel.created_at <= to_datetime)

        if conditions:
            query = query.filter(and_(*conditions))

        query = query.order_by(EventLogModel.created_at.desc()).limit(limit).offset(offset)

        models = query.all()
        return [self._model_to_entity(m) for m in models]

    def _model_to_entity(self, model: EventLogModel) -> EventLog:
        changes = json.loads(model.changes) if model.changes else None
        metadata = json.loads(model.metadata_json) if model.metadata_json else None

        event = EventLog(
            source=model.source,
            action=EventAction(model.action) if model.action in EventAction._value2member_map_ else EventAction.OTHER,
            entity_type=model.entity_type,
            entity_id=model.entity_id,
            actor_user_id=model.actor_user_id,
            description=model.description,
            changes=changes,
            metadata=metadata,
            request_id=model.request_id,
        )
        # Atribui atributos de BaseEntity
        event.id = model.id
        event.created_at = model.created_at
        event.updated_at = model.updated_at
        return event