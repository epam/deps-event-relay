from asyncio import Lock, Queue, create_task, gather
from collections import defaultdict
from contextlib import suppress

from deps_event_relay.domain.model import EventToRelay, EventWithTenant

QueueWithEvents = Queue[EventToRelay]
QueueWithEventsStorage = defaultdict[str, list[QueueWithEvents]]
__all__ = ["QueueManager"]


class QueueManager:
    def __init__(self):
        self._tenant_queue_mapping: QueueWithEventsStorage = defaultdict(list)
        self._lock = Lock()

    async def initialize_queue(self, tenant: str) -> QueueWithEvents:
        new_queue: QueueWithEvents = Queue()
        async with self._lock:
            self._tenant_queue_mapping[tenant].append(new_queue)
        return new_queue

    async def publish(self, tenant: str, event: EventToRelay):
        tasks = [create_task(queue.put(event)) for queue in self._tenant_queue_mapping[tenant]]
        await gather(*tasks)

    async def drop_queue(self, tenant: str, queue: QueueWithEvents) -> None:
        async with self._lock:
            with suppress(ValueError):
                self._tenant_queue_mapping.get(tenant, []).remove(queue)
