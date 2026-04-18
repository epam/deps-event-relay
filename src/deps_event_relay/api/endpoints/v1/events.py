import json
from http import HTTPStatus
from typing import AsyncGenerator

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Request
from sse_starlette import EventSourceResponse

from deps_event_relay.application import EventRelayService
from deps_event_relay.containers import Containers
from deps_event_relay.domain.model import EventToRelay

from ...endpoint_marker import MarkerRoute
from ...endpoint_visibility import Visibility

__all__ = ["events_router"]

events_router = APIRouter(prefix="/stream", tags=["Events"], route_class=MarkerRoute)


async def make_event_source_format_from_domain_event(
    event_generator: AsyncGenerator[EventToRelay, None],
) -> AsyncGenerator[dict, None]:
    async for event in event_generator:
        event_type = event.__class__.__name__
        event_payload = json.dumps(event.as_camelcase_dict())
        yield {"event": event_type, "data": event_payload}


@events_router.get("", status_code=HTTPStatus.OK, openapi_extra={"visibility": Visibility.PUBLIC})
@inject
async def subscribe_to_events(
    tenant_id: str = Depends(Provide[Containers.current_user_tenant]),
    event_relay_service: EventRelayService = Depends(Provide[Containers.event_relay]),
):
    event_source_generator = event_relay_service.subscribe(tenant=tenant_id)
    sse_event_generator = make_event_source_format_from_domain_event(event_source_generator)
    return EventSourceResponse(sse_event_generator, media_type="text/event-stream")
