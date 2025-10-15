from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from datetime import datetime


@dataclass
class EventLogResponseDTO:
    """DTO de resposta para eventos do log"""
    id: str
    source: str
    action: str
    entity_type: Optional[str]
    entity_id: Optional[str]
    actor_user_id: Optional[str]
    description: Optional[str]
    changes: Optional[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]]
    request_id: Optional[str]
    created_at: datetime
    updated_at: datetime