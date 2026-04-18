import logging
from multiprocessing import Queue

from dependency_injector.wiring import Provide, inject
from deps_message_flow.events.subscriber.domain_event_envelope import (
    DomainEventEnvelope,
)

from deps_event_relay.containers import Containers
from deps_event_relay.domain.model import EventToRelay, EventWithTenant

logger = logging.getLogger(__name__)

__all__ = ["common_event_handler"]


@inject
def common_event_handler(
    dee: DomainEventEnvelope[EventToRelay],
    tenant_id: str = Provide[Containers.current_user_tenant],
    multiprocessing_queue: Queue = Provide[Containers.multiprocessing_queue],
) -> None:
    logger.info(f"Handling event {dee.event!r}")
    multiprocessing_queue.put(EventWithTenant(event=dee.event, tenant_id=tenant_id))
    logger.info(f"Handled event {dee.event!r}")
