"""Tests for the v5 runtime."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock
from datetime import datetime
from mobile_fuel_stations.coordinator import MobileFuelStationsCoordinator as Coordinator


def test_movement_respects_threshold_and_cooldown():
    owner = SimpleNamespace(stopped=False,is_manual=False,options={"movement_threshold":2},
        last_update_result="ok",last_update_attempt=None,current_distance_km=1,
        async_request_refresh=AsyncMock())
    asyncio.run(Coordinator._movement(owner,None))
    owner.async_request_refresh.assert_not_called()
    owner.current_distance_km=3
    asyncio.run(Coordinator._movement(owner,None))
    owner.last_update_attempt=datetime.now().astimezone()
    asyncio.run(Coordinator._movement(owner,None))
    owner.async_request_refresh.assert_awaited_once()
