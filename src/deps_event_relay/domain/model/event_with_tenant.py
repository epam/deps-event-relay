from dataclasses import dataclass

from .base import EventToRelay

__all__ = ["EventWithTenant"]


@dataclass
class EventWithTenant:
    event: EventToRelay
    tenant_id: str
