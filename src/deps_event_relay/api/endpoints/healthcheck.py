from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from deps_event_relay.api.endpoint_marker import MarkerRoute
from deps_event_relay.api.endpoint_visibility import Visibility

__all__ = ["healthcheck_router"]

healthcheck_router = APIRouter(route_class=MarkerRoute)


@healthcheck_router.get(
    "/healthcheck",
    tags=["Debug"],
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def service_healthcheck():
    try:
        return JSONResponse(content={}, status_code=status.HTTP_200_OK)
    except Exception:
        return JSONResponse(content={}, status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
