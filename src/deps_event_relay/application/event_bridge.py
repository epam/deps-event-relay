from asyncio import CancelledError, get_running_loop
from concurrent.futures import ThreadPoolExecutor
from logging import getLogger
from multiprocessing import Queue as MultiprocessingQueue
from queue import Empty

from deps_event_relay.domain.model import EventWithTenant

from .queue_manager import QueueManager

__all__ = ["EventBridge"]


class EventBridge:
    def __init__(
        self,
        queue: MultiprocessingQueue,
        queue_manager: QueueManager,
    ):
        self._queue = queue
        self._queue_manager = queue_manager
        self._loop = get_running_loop()
        self._logger = getLogger(self.__class__.__name__)

    async def consume(self) -> None:
        try:
            await self._run_bridging_jobs()
        except Exception as e:
            self._logger.exception("Exception occurred while consuming: %s", e, exc_info=True)
        finally:
            self._logger.info("Queue listener shutdown complete")

    async def _run_bridging_jobs(self) -> None:
        with ThreadPoolExecutor(max_workers=1) as executor:
            await self._run_until_interrupted(executor)

    async def _run_until_interrupted(self, executor: ThreadPoolExecutor) -> None:
        while True:
            try:
                await self._bridging_iteration(executor)
            except CancelledError:
                self._logger.info("Queue listener task cancelled")
                break
            except Exception as e:
                self._logger.exception("Exception occurred while waiting for event: %s", e, exc_info=True)

    async def _bridging_iteration(self, executor: ThreadPoolExecutor) -> None:
        if event_with_tenant := await self._loop.run_in_executor(executor, self._get_with_timeout_from_queue):
            event, tenant = event_with_tenant.event, event_with_tenant.tenant_id
            await self._queue_manager.publish(event=event, tenant=tenant)

    def _get_with_timeout_from_queue(self) -> EventWithTenant | None:
        try:
            return self._queue.get(timeout=0.5)
        except Empty:
            return None
