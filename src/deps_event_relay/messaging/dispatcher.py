import logging

from deps_message_flow.events.subscriber import (
    DomainEventDispatcher,
    DomainEventHandlersBuilder,
)
from deps_message_flow.messaging.consumer import IMessageConsumer
from deps_message_flow.messaging.producer import IMessageProducer

from deps_event_relay.constants import (
    BATCH_EXCHANGER,
    DOCUMENTS_EXCHANGER,
    EVENTS_QUEUE,
    FILE_EXCHANGER,
    REFERENCE_LAYOUT_EXCHANGER,
)
from deps_event_relay.domain.model import (
    BatchFileStatusUpdated,
    BatchProcessed,
    BatchStatusUpdated,
    DocumentStateUpdated,
    FileStateUpdated,
    ReferenceLayoutStateUpdated,
    TestEvent,
)

from ..event_collector import EventCollector

_logger = logging.getLogger(__name__)


def register_core_events() -> DomainEventHandlersBuilder:
    from deps_event_relay.messaging.handlers import common_event_handler  # noqa: WPS433

    builder = (
        DomainEventHandlersBuilder.for_aggregate_type(DOCUMENTS_EXCHANGER)
        .on_event(TestEvent, common_event_handler)
        .on_event(DocumentStateUpdated, common_event_handler)
        .and_for_aggregate_type(BATCH_EXCHANGER)
        .on_event(BatchStatusUpdated, common_event_handler)
        .on_event(BatchProcessed, common_event_handler)
        .on_event(BatchFileStatusUpdated, common_event_handler)
        .and_for_aggregate_type(FILE_EXCHANGER)
        .on_event(FileStateUpdated, common_event_handler)
        .and_for_aggregate_type(REFERENCE_LAYOUT_EXCHANGER)
        .on_event(ReferenceLayoutStateUpdated, common_event_handler)
    )
    return builder


def register_custom_events(builder: DomainEventHandlersBuilder, custom_events) -> DomainEventHandlersBuilder:
    from deps_event_relay.messaging.handlers import common_event_handler  # noqa: WPS433

    loader = EventCollector(custom_events)
    loader.load_events()
    for exchange, event_classes in loader.events_of_exchange.items():
        builder = builder.and_for_aggregate_type(exchange)
        for EventClass in event_classes:  # noqa: N806
            builder = builder.on_event(EventClass, common_event_handler)

    return builder


def make_message_dispatcher(
    subscriber: IMessageConsumer,
    producer: IMessageProducer,
    custom_events,
) -> IMessageConsumer:
    builder = register_core_events()
    builder = register_custom_events(builder, custom_events)
    events_handlers = builder.for_queue(EVENTS_QUEUE).build()
    ded = DomainEventDispatcher(events_handlers, subscriber)
    ded.initialize()

    _logger.info("Start consuming....")

    return subscriber
