import os
from contextlib import contextmanager

import pytest


@contextmanager
def set_custom_events_env(env_value: str):
    os.environ["CUSTOM_EVENTS"] = env_value
    yield
    os.environ.pop("CUSTOM_EVENTS")


@pytest.fixture
def correct_event_payload_1():
    return {
        "exchange": "test",
        "type": "NewType",
        "schema": [
            {"name": "aaa", "type": "int"},
            {"name": "bbb", "type": "float"},
        ],
    }


@pytest.fixture
def correct_event_payload_2():
    return {
        "exchange": "test",
        "type": "NewType2",
        "schema": [
            {"name": "ccc", "type": "str"},
            {"name": "ddd", "type": "dict"},
        ],
    }


@pytest.fixture
def incorrect_event_payload():
    return {
        "wtf": "is here",
    }
