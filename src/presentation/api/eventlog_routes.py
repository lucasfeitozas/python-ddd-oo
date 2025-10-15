from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from sqlalchemy.orm import Session

from ...application.use_cases.eventlog_use_cases import EventLogUseCases
from ...application.dto.eventlog_dto import EventLogResponseDTO
from ...infrastructure.database.connection import get_db
from ...infrastructure.repositories.sqlalchemy_event_log_repository import SQLAlchemyEventLogRepository


router = APIRouter(prefix="/eventlogs", tags=["eventlogs"])


def get_eventlog_use_cases(db: Session = Depends(get_db)) -> EventLogUseCases:
    repository = SQLAlchemyEventLogRepository(db)
    return EventLogUseCases(repository)


@router.get("/", response_model=List[EventLogResponseDTO])
async def list_event_logs(
    entity_type: Optional[str] = Query(default=None),
    entity_id: Optional[str] = Query(default=None),
    action: Optional[str] = Query(default=None),
    actor_user_id: Optional[str] = Query(default=None),
    source: Optional[str] = Query(default=None),
    description_query: Optional[str] = Query(default=None, description="Busca textual em description"),
    from_datetime: Optional[datetime] = Query(default=None),
    to_datetime: Optional[datetime] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    use_cases: EventLogUseCases = Depends(get_eventlog_use_cases),
) -> List[EventLogResponseDTO]:
    """Lista eventos com filtros e paginação"""
    return await use_cases.list_events(
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        actor_user_id=actor_user_id,
        source=source,
        description_query=description_query,
        from_datetime=from_datetime,
        to_datetime=to_datetime,
        limit=limit,
        offset=offset,
    )