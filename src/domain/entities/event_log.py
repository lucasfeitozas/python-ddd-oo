from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any

from .base import BaseEntity


class EventAction(Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    ACTIVATE = "activate"
    DEACTIVATE = "deactivate"
    SUSPEND = "suspend"
    OTHER = "other"


@dataclass
class EventLog(BaseEntity):
    """Entidade de log de eventos centralizada.

    Mantém o histórico de ocorrências do sistema para auditoria.
    """

    source: str = "system"
    action: EventAction = EventAction.OTHER
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    actor_user_id: Optional[str] = None
    description: Optional[str] = None
    changes: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    request_id: Optional[str] = None

    def __post_init__(self):
        if not self.source or len(self.source.strip()) == 0:
            raise ValueError("Fonte do evento não pode ser vazia")
        # Normaliza action se vier como string
        if isinstance(self.action, str):
            try:
                self.action = EventAction(self.action)
            except ValueError:
                self.action = EventAction.OTHER