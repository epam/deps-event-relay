import json

import pytest

from deps_event_relay.event_collector import EventCollector
from deps_event_relay.settings import Settings

from .conftest import set_custom_events_env


def test_event_collector__valid_events__collected(correct_event_payload_1, correct_event_payload_2):
    with set_custom_events_env(json.dumps([correct_event_payload_1, correct_event_payload_2])):
        settings = Settings()
    collector = EventCollector(settings.model_dump()["custom_events"])
    collector.load_events()
    assert [*collector.events_of_exchange.keys()] == ["test"]
    event_classes = collector.events_of_exchange["test"]
    assert len(event_classes) == 2
    Class1, Class2 = event_classes
    assert Class1.__name__ == "NewType"
    assert Class2.__name__ == "NewType2"
    assert Class1(aaa=1, bbb=1.0)
    assert Class2(ccc="1", ddd={1: 1})
    with pytest.raises(Exception):
        Class1(wrong_attribute=1, another_wrong_attribute=2)
