import logging
from typing import AsyncGenerator

from deps_event_relay.domain.model import EventToRelay

from .queue_manager import QueueManager

__all__ = ["EventRelayService"]


class EventRelayService:
    def __init__(self, queue_manager: QueueManager):
        self._queue_manager = queue_manager
        self._logger = logging.getLogger(self.__class__.__name__)

    async def subscribe(self, tenant: str) -> AsyncGenerator[EventToRelay, None]:
        queue = await self._queue_manager.initialize_queue(tenant)
        self._logger.info("User is connected, created %s", queue)
        try:
            self._logger.info("Subscribing to %s", queue)
            while True:  # noqa: WPS457
                event = await queue.get()
                self._logger.debug("Received event %s from %s", event, queue)
                yield event
        except Exception as exc:
            self._logger.exception("Exception occurred while waiting for event: %s", exc, exc_info=True)
        finally:
            self._logger.info("User is disconnected, closing %s", queue)
            await self._queue_manager.drop_queue(tenant, queue)
