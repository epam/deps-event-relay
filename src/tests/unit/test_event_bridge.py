import asyncio

import pytest

from deps_event_relay.application import EventBridge, QueueManager
from deps_event_relay.domain.model import EventWithTenant, TestEvent


@pytest.mark.asyncio
async def test_listen_queue_event_sent__event_read(multiprocessing_queue, queue_manager: QueueManager):
    test_tenant = "test_tenant"
    test_event = TestEvent("test")
    queue = await queue_manager.initialize_queue(test_tenant)
    event_with_tenant = EventWithTenant(tenant_id=test_tenant, event=test_event)
    task = asyncio.create_task(EventBridge(queue=multiprocessing_queue, queue_manager=queue_manager).consume())
    await asyncio.sleep(3)
    multiprocessing_queue.put(event_with_tenant)
    await asyncio.sleep(3)
    task.cancel()
    something_in_queue = await queue.get()
    assert something_in_queue == test_event
