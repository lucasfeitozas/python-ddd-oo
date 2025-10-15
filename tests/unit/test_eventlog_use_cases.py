import pytest
from datetime import datetime, timedelta

from src.application.use_cases.eventlog_use_cases import EventLogUseCases
from src.domain.repositories.event_log_repository import EventLogRepository
from src.domain.entities.event_log import EventLog, EventAction


class FakeEventLogRepository(EventLogRepository):
    def __init__(self, events):
        self.events = events
        self.last_filters = {}

    async def record(self, event: EventLog) -> EventLog:
        self.events.append(event)
        return event

    async def filter_events(
        self,
        entity_type=None,
        entity_id=None,
        action=None,
        actor_user_id=None,
        source=None,
        description_query=None,
        from_datetime=None,
        to_datetime=None,
        limit: int = 100,
        offset: int = 0,
    ):
        self.last_filters = {
            "entity_type": entity_type,
            "entity_id": entity_id,
            "action": action,
            "actor_user_id": actor_user_id,
            "source": source,
            "description_query": description_query,
            "from_datetime": from_datetime,
            "to_datetime": to_datetime,
            "limit": limit,
            "offset": offset,
        }
        return self.events


def make_event(source: str, action: EventAction, description: str) -> EventLog:
    ev = EventLog(source=source, action=action, description=description)
    # Atribui timestamps para evitar None nos DTOs
    now = datetime.utcnow()
    ev.created_at = now
    ev.updated_at = now + timedelta(seconds=1)
    ev.id = "ev-" + action.value
    return ev


class TestEventLogUseCases:
    @pytest.mark.asyncio
    async def test_list_events_forwards_description_query(self):
        events = [
            make_event("users", EventAction.CREATE, "Cadastro de usuário"),
            make_event("rentals", EventAction.UPDATE, "Atualização de aluguel"),
        ]
        repo = FakeEventLogRepository(events)
        use_cases = EventLogUseCases(repo)

        dtos = await use_cases.list_events(
            entity_type=None,
            entity_id=None,
            action="create",
            actor_user_id=None,
            source="users",
            description_query="Cadastro",
            limit=50,
            offset=0,
        )

        # Verifica forwarding de filtros (principalmente description_query)
        assert repo.last_filters["description_query"] == "Cadastro"
        assert repo.last_filters["source"] == "users"
        assert repo.last_filters["action"] == EventAction.CREATE

        # Verifica mapeamento para DTO
        assert len(dtos) == 2
        assert dtos[0].id == "ev-create"
        assert dtos[0].source == "users"
        assert dtos[0].action == "create"
        assert dtos[0].description == "Cadastro de usuário"
        assert dtos[0].created_at is not None
        assert dtos[0].updated_at is not None