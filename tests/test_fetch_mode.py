"""Version 5 contract. Earlier contracts are retained in the 0.8.x history."""
import asyncio
from unittest.mock import AsyncMock
from types import SimpleNamespace
from mobile_fuel_stations.coordinator import MobileFuelStationsCoordinator as Coordinator
from mobile_fuel_stations.const import DEFAULT_FETCH_MODE


def test_manual_only_refreshes_on_request():
    assert DEFAULT_FETCH_MODE == "automatic"
    owner = SimpleNamespace(stopped=False, is_manual=True, async_refresh=AsyncMock(),
                            async_request_refresh=AsyncMock())
    Coordinator.start(owner)
    asyncio.run(Coordinator._movement(owner,None))
    owner.async_request_refresh.assert_not_called()
    asyncio.run(Coordinator.async_manual_refresh(owner))
    owner.async_refresh.assert_awaited_once()
    owner.stopped = True
    asyncio.run(Coordinator.async_manual_refresh(owner))
    owner.async_refresh.assert_awaited_once()
