from deps_message_flow.events.subscriber.domain_event_envelope import (
    DomainEventEnvelope,
)

from deps_event_relay.domain.model import TestEvent
from deps_event_relay.messaging.handlers import common_event_handler


def test_common_event_handler__message_sent_to_queue(multiprocessing_queue):
    event = TestEvent(test="test")
    dee = DomainEventEnvelope(message=..., event=event, aggregate_type="test", aggregate_id="test", event_id="test")
    common_event_handler(dee)
    result = multiprocessing_queue.get()
    assert result.event == event
    assert result.tenant_id == "organisation"
