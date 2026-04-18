from dataclasses import dataclass
from typing import Any

from .base import EventToRelay

__all__ = [
    "TestEvent",
    "DocumentStateUpdated",
    "BatchProcessed",
    "BatchStatusUpdated",
    "BatchFileStatusUpdated",
    "FileStateUpdated",
    "ReferenceLayoutStateUpdated",
]


@dataclass
class TestEvent(EventToRelay):
    test: str


@dataclass
class DocumentStateUpdated(EventToRelay):
    document_id: str
    state: str
    metadata: dict[str, Any]


@dataclass
class BatchProcessed(EventToRelay):
    id: str
    status: str


@dataclass
class BatchStatusUpdated(EventToRelay):
    id: str
    status: str


@dataclass
class BatchFileStatusUpdated(EventToRelay):
    file_id: str
    status: str
    batch_id: str


@dataclass
class FileStateUpdated(EventToRelay):
    file_id: str
    state: str
    metadata: dict[str, Any]
    error_message: str | None = None


@dataclass
class ReferenceLayoutStateUpdated(EventToRelay):
    reference_layout_id: str
    prototype_id: str
    state: str
