from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List

from ..entities.event_log import EventLog, EventAction


class EventLogRepository(ABC):
    """Interface do repositório de logs de eventos"""

    @abstractmethod
    async def record(self, event: EventLog) -> EventLog:
        """Persiste um evento no log"""
        pass

    @abstractmethod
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
        """Busca eventos aplicando filtros e paginação"""
        pass