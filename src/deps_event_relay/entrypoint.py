import logging
import os
from asyncio import create_task
from multiprocessing import Process
from typing import Awaitable, Callable

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import Response

from deps_event_relay import api, constants, messaging
from deps_event_relay.api.error_handlers import json_event_relay_error_handler
from deps_event_relay.containers import Containers
from deps_event_relay.domain.exceptions import AuthError
from deps_event_relay.infrastructure.access_management import user
from deps_event_relay.settings import Settings

from .event_collector import EventCollector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def initialize_containers(settings: Settings) -> Containers:
    containers = Containers(messaging_driver_settings=settings.messaging_driver_settings)
    containers.config.from_pydantic(settings)
    containers.init_resources()
    containers.wire(
        packages=[api, messaging],
    )

    containers.message_brokers.broker_client().user_context = user

    containers.core.wire(
        modules=[api.endpoints.service_info],
    )
    return containers


def create_fastapi(containers: Containers) -> FastAPI:  # noqa: WPS213
    def register_auth(app: FastAPI):
        api.add_auth_to_openapi(app)

        @app.middleware("http")
        async def handle_authorization(
            request: Request,
            call_next: Callable[[Request], Awaitable[Response]],
        ) -> Response:
            try:
                api.auth.set_user_from_token(request)
            except AuthError as err:
                return json_event_relay_error_handler(err, err.status_code)
            return await call_next(request)

    def register_events() -> None:
        EventCollector(containers.config.custom_events()).load_events()

    initialize_instrumentation(containers)

    fastapi_app = FastAPI(
        title=constants.PROJECT_NAME,
        version=containers.config.version(),
        docs_url=f"{constants.V1_API_PREFIX}{constants.SWAGGER_DOC_URL}"
        if containers.config.documentation_enabled()
        else None,
        description=constants.DESCRIPTION,
        openapi_url=f"{constants.V1_API_PREFIX}/openapi.json" if containers.config.documentation_enabled() else None,
    )
    fastapi_app.include_router(api.debug_router, prefix=constants.BASE_API_PREFIX)
    fastapi_app.include_router(api.healthcheck_router, prefix=constants.BASE_API_PREFIX)
    fastapi_app.include_router(api.service_info_router, prefix=constants.BASE_API_PREFIX)
    fastapi_app.include_router(api.v1_router, prefix=constants.BASE_API_PREFIX)
    fastapi_app.containers = containers

    register_auth(fastapi_app)

    if containers.config.instrumentation_enabled():
        from deps_observability_instrumentation import (  # noqa: WPS433
            instrument_fast_api,
        )

        instrument_fast_api(fastapi_app)

    # required for api to unpickle message payloads.
    register_events()
    return fastapi_app


def run_api(fastapi_app: FastAPI):
    options = {
        "host": "0.0.0.0",  # noqa: S104
        "port": 8000,
        "log_level": os.getenv("LOG_LEVEL", "debug").lower(),
        "workers": 1,
        "reload": False,
        "debug": False,
    }
    uvicorn.run(fastapi_app, **options)


def run_message_dispatcher(containers: Containers) -> None:
    initialize_instrumentation(containers)

    dispatcher = containers.message_dispatcher()
    dispatcher.start_consuming()


def run_service_processes():
    settings = Settings()
    containers = initialize_containers(settings)
    fastapi_app = create_fastapi(containers)

    @fastapi_app.on_event("startup")
    async def start_listening_multiprocessing_queue():
        bridge_service = containers.event_bridge()
        create_task(bridge_service.consume())

    api_process = Process(target=run_api, args=(fastapi_app,), daemon=True)
    api_process.start()
    run_message_dispatcher(containers)


def initialize_instrumentation(containers: Containers) -> None:
    if containers.config.instrumentation_enabled():
        logger.info("Instrumentation enabled.")
        from deps_observability_instrumentation import (  # noqa: WPS433
            instrument_messaging,
            setup_instrumentation,
        )

        setup_instrumentation()
        instrument_messaging(containers.messaging.producer(), containers.messaging.consumer())


def send_test_events():
    from uuid import uuid4

    from deps_event_relay.domain.model import TestEvent

    settings = Settings()
    containers = initialize_containers(settings)
    current_user = containers.current_user()
    user_data = {
        "email": "some_person@epam.com",
        "first_name": "Some",
        "last_name": "Person",
        "groups": ["deprecated_field"],
        "organisation": "deps-admins",
        "roles": [],
        "subject": str(uuid4()),
    }
    current_user.set(user_data)
    containers.domain_event_publisher().publish(
        constants.DOCUMENTS_EXCHANGER,
        uuid4().hex,
        [TestEvent(test=f"{index}") for index in range(10)],
    )
