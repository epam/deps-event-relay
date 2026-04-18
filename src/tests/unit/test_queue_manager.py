import asyncio
from asyncio import gather

import pytest

from deps_event_relay.application import QueueManager
from deps_event_relay.domain.model import TestEvent


@pytest.mark.asyncio
async def test_queue_manager__several_consumers__delivered_to_all(queue_manager: QueueManager):
    tenant_id = "tenant_id"
    test_event = TestEvent("test")
    queues_to_deliver = await gather(*[queue_manager.initialize_queue(tenant_id) for _ in range(5)])
    queues_to_not_deliver = await gather(*[queue_manager.initialize_queue("not_tenant_id") for _ in range(5)])
    await queue_manager.publish(tenant_id, test_event)
    for queue in queues_to_deliver:
        assert await queue.get() == test_event

    for queue in queues_to_not_deliver:
        assert queue.empty()
