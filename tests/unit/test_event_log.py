import pytest
import asyncio

from src.domain.entities.event_log import EventLog, EventAction
from src.domain.services.event_log_service import EventLogDomainService
from src.domain.repositories.event_log_repository import EventLogRepository


class FakeEventLogRepository(EventLogRepository):
    """Repositório fake para capturar eventos gravados"""

    def __init__(self):
        self.events = []

    async def record(self, event: EventLog) -> EventLog:
        self.events.append(event)
        return event

    async def filter_events(self, **kwargs):
        return self.events


class TestEventLogEntity:
    def test_action_normalization_from_string(self):
        event = EventLog(source="users", action="create")
        assert event.action == EventAction.CREATE

    def test_invalid_action_defaults_to_other(self):
        event = EventLog(source="system", action="unknown_action")
        assert event.action == EventAction.OTHER

    def test_source_cannot_be_empty(self):
        with pytest.raises(ValueError, match="Fonte do evento não pode ser vazia"):
            EventLog(source="", action=EventAction.OTHER)


class TestEventLogDomainService:
    @pytest.mark.asyncio
    async def test_log_event_records_event(self):
        repo = FakeEventLogRepository()
        service = EventLogDomainService(repo)

        event = await service.log_event(
            source="users",
            action=EventAction.CREATE,
            entity_type="User",
            entity_id="user-1",
            actor_user_id="actor-1",
            description="Usuário criado",
            changes={"name": {"from": None, "to": "João"}},
            metadata={"ip": "127.0.0.1"},
            request_id="req-123",
        )

        assert len(repo.events) == 1
        saved = repo.events[0]
        assert saved is event
        assert saved.source == "users"
        assert saved.action == EventAction.CREATE
        assert saved.entity_type == "User"
        assert saved.entity_id == "user-1"
        assert saved.actor_user_id == "actor-1"
        assert saved.description == "Usuário criado"
        assert saved.changes == {"name": {"from": None, "to": "João"}}
        assert saved.metadata == {"ip": "127.0.0.1"}
        assert saved.request_id == "req-123"

    @pytest.mark.asyncio
    async def test_helper_log_user_created(self):
        repo = FakeEventLogRepository()
        service = EventLogDomainService(repo)

        event = await service.log_user_created(user_id="u-1", actor_user_id="admin-1", description="Cadastro")

        assert event.source == "users"
        assert event.action == EventAction.CREATE
        assert event.entity_type == "User"
        assert event.entity_id == "u-1"
        assert event.actor_user_id == "admin-1"
        assert event.description == "Cadastro"