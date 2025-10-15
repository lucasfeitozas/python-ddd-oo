from typing import Optional, Dict, Any

from ..entities.event_log import EventLog, EventAction
from ..repositories.event_log_repository import EventLogRepository


class EventLogDomainService:
    """Serviço de domínio para registrar eventos do sistema.

    Uso centralizado para auditoria e histórico.
    """

    def __init__(self, repository: EventLogRepository):
        self.repository = repository

    async def log_event(
        self,
        *,
        source: str,
        action: EventAction,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        actor_user_id: Optional[str] = None,
        description: Optional[str] = None,
        changes: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        request_id: Optional[str] = None,
    ) -> EventLog:
        event = EventLog(
            source=source,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            actor_user_id=actor_user_id,
            description=description,
            changes=changes,
            metadata=metadata,
            request_id=request_id,
        )
        return await self.repository.record(event)

    # Métodos auxiliares para eventos comuns
    async def log_user_created(self, user_id: str, actor_user_id: Optional[str] = None, description: Optional[str] = None):
        return await self.log_event(
            source="users",
            action=EventAction.CREATE,
            entity_type="User",
            entity_id=user_id,
            actor_user_id=actor_user_id,
            description=description,
        )

    async def log_user_updated(self, user_id: str, changes: Optional[Dict[str, Any]] = None, actor_user_id: Optional[str] = None):
        return await self.log_event(
            source="users",
            action=EventAction.UPDATE,
            entity_type="User",
            entity_id=user_id,
            actor_user_id=actor_user_id,
            changes=changes,
        )

    async def log_user_status(self, user_id: str, status_action: EventAction, actor_user_id: Optional[str] = None):
        return await self.log_event(
            source="users",
            action=status_action,
            entity_type="User",
            entity_id=user_id,
            actor_user_id=actor_user_id,
        )

    async def log_user_login(self, user_id: str):
        return await self.log_event(
            source="auth",
            action=EventAction.LOGIN,
            entity_type="User",
            entity_id=user_id,
            actor_user_id=user_id,
        )