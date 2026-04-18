from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from starlette.testclient import TestClient

from deps_event_relay import Settings
from deps_event_relay.entrypoint import create_fastapi, initialize_containers
from deps_event_relay.infrastructure.access_management import user


@pytest.fixture(scope="session")
def create_containers():
    settings = Settings()
    return initialize_containers(settings)


@pytest.fixture(scope="session")
def app(create_containers) -> FastAPI:
    fastapi_app = create_fastapi(create_containers)
    yield fastapi_app


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="session")
def containers(app):
    return app.containers


@pytest.fixture(autouse=True, scope="session")
def domain_event_publisher_session_mock(containers):
    mock = Mock(containers.domain_event_publisher())
    containers.domain_event_publisher.override(mock)

    yield mock

    containers.domain_event_publisher.reset_override()


@pytest.fixture(autouse=True)
def domain_event_publisher_mock(domain_event_publisher_session_mock):
    domain_event_publisher_session_mock.reset_mock()

    yield domain_event_publisher_session_mock


@pytest.fixture
def multiprocessing_queue(containers):
    return containers.multiprocessing_queue()


@pytest.fixture
def queue_manager(containers):
    return containers.queue_manager()


@pytest.fixture
def deps_token():
    return {
        "organisation": "organisation",
        "subject": "subject",
        "token": "token",
        "roles": [],
        "groups": ["group"],
    }


@pytest.fixture(autouse=True)
def set_user(deps_token):
    user.set(deps_token)
