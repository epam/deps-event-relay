import sys
from collections import defaultdict
from logging import getLogger
from types import ModuleType
from typing import Type, TypedDict

from more_itertools.recipes import flatten

from deps_event_relay.domain.model import EventClassBuilder, EventToRelay, FieldType

__all__ = ["EventCollector"]

EventToRelayChildClass = Type[EventToRelay]


class _FieldSchema(TypedDict):
    name: str
    type: FieldType


class _CustomEventSchema(TypedDict):
    exchange: str
    type: str
    fields_schema: list[_FieldSchema]


class EventCollector:
    def __init__(self, custom_events: list[_CustomEventSchema]) -> None:
        self._events_of_exchange: defaultdict[str, list[EventToRelayChildClass]] = defaultdict(list)
        self._custom_events = custom_events
        self._logger = getLogger(self.__class__.__name__)

    def load_events(self) -> None:
        for custom_event in self._custom_events:
            exchange = custom_event["exchange"]
            new_event_class = self._parse_event_config_to_entity(custom_event)
            self._events_of_exchange[exchange].append(new_event_class)
        self._logger.info(f"Following events has been loaded from the config: {self._events_of_exchange}")
        self._register_events_to_module()

    @property
    def events_of_exchange(self) -> defaultdict[str, list[EventToRelayChildClass]]:
        return self._events_of_exchange

    def _parse_event_config_to_entity(self, custom_event: _CustomEventSchema) -> Type[EventToRelay]:
        class_name = custom_event["type"]
        fields = {f["name"]: f["type"] for f in custom_event["fields_schema"]}
        return self._make_event_class(type_=class_name, **fields)

    def _make_event_class(self, type_: str, **fields: FieldType) -> Type[EventToRelay]:
        builder = EventClassBuilder(type_)
        for name, field_type in fields.items():
            builder = builder.with_field(name=name, type_=field_type)
        return builder.build()

    def _register_events_to_module(self):
        """
        Required for events to be pickable. Both processes should know where to find those models,
        that's why they're being registered to the virtual module.
        """
        new_module = ModuleType("runtime_events")
        for event in flatten(self._events_of_exchange.values()):
            event.__module__ = new_module.__name__
            setattr(new_module, event.__name__, event)
        sys.modules[new_module.__name__] = new_module
