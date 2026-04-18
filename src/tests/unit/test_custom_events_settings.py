import json
import os

import pytest

from deps_event_relay.settings import Settings

from .conftest import set_custom_events_env


def test_custom_events__valid_event__parsed_correctly(correct_event_payload_1, correct_event_payload_2):
    env_value = json.dumps([correct_event_payload_1, correct_event_payload_2])
    with set_custom_events_env(env_value):
        parsed_events = Settings().custom_events

        assert len(parsed_events) == 2
        for parsed_event, event_dict in zip(parsed_events, [correct_event_payload_1, correct_event_payload_2]):
            assert parsed_event.exchange == event_dict["exchange"]
            assert parsed_event.type == event_dict["type"]

            parsed_event_schema = parsed_event.fields_schema
            for parsed_schema_field, event_schema_field in zip(parsed_event.fields_schema, event_dict["schema"]):
                assert parsed_schema_field.name == event_schema_field["name"]
                assert event_schema_field["type"] in str(parsed_schema_field.type)


def test_custom_events__invalid_event__nothing_parsed(incorrect_event_payload):
    env_value = json.dumps([incorrect_event_payload])
    with set_custom_events_env(env_value), pytest.raises(ValueError):
        Settings()
