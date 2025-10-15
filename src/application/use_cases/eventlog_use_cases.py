from typing import Optional, List
from datetime import datetime

from ..dto.eventlog_dto import EventLogResponseDTO
from ...domain.entities.event_log import EventLog, EventAction
from ...domain.repositories.event_log_repository import EventLogRepository


class EventLogUseCases:
    """Use cases para consulta de logs de eventos"""

    def __init__(self, repository: EventLogRepository):
        self.repository = repository

    async def list_events(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        action: Optional[str] = None,
        actor_user_id: Optional[str] = None,
        source: Optional[str] = None,
        description_query: Optional[str] = None,
        from_datetime: Optional[datetime] = None,
        to_datetime: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[EventLogResponseDTO]:
        # Converte action string para EventAction, se aplicável
        action_enum = None
        if action:
            try:
                action_enum = EventAction(action)
            except ValueError:
                action_enum = None

        events = await self.repository.filter_events(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action_enum,
            actor_user_id=actor_user_id,
            source=source,
            description_query=description_query,
            from_datetime=from_datetime,
            to_datetime=to_datetime,
            limit=limit,
            offset=offset,
        )
        return [self._to_dto(e) for e in events]

    def _to_dto(self, event: EventLog) -> EventLogResponseDTO:
        return EventLogResponseDTO(
            id=event.id,
            source=event.source,
            action=event.action.value if isinstance(event.action, EventAction) else str(event.action),
            entity_type=event.entity_type,
            entity_id=event.entity_id,
            actor_user_id=event.actor_user_id,
            description=event.description,
            changes=event.changes,
            metadata=event.metadata,
            request_id=event.request_id,
            created_at=event.created_at,
            updated_at=event.updated_at,
        )