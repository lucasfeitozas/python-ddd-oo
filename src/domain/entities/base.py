from abc import ABC
from datetime import datetime
from typing import Optional
import uuid


class BaseEntity(ABC):
    """Classe base para todas as entidades do domínio"""
    
    def __init__(self, id: Optional[str] = None, created_at: Optional[datetime] = None, 
                 updated_at: Optional[datetime] = None):
        self.id = id or str(uuid.uuid4())
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        return hash(self.id)
