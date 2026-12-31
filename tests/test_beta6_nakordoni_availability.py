"""Tests for the v5 runtime."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import pytest
from mobile_fuel_stations.travel import refresh
from mobile_fuel_stations.const import DOMAIN


@pytest.mark.asyncio
@pytest.mark.parametrize("markets,remaining,calls", [((),10,0),(("NL",),0,0),(("DE",),10,0)])
async def test_market_quota_and_shared_account(markets,remaining,calls):
    hass=SimpleNamespace(data={DOMAIN:{}})
    with patch("mobile_fuel_stations.travel.NakordoniProvider") as factory, patch(
            "mobile_fuel_stations.travel.asyncio.sleep", AsyncMock()):
        client=factory.return_value
        client.async_get_account_usage=AsyncMock(return_value=SimpleNamespace(
            markets_approved=markets, fuel=SimpleNamespace(remaining=remaining)))
        client.async_search=AsyncMock(return_value=[])
        client.last_response_metadata=None
        for _ in range(2):
            owner=SimpleNamespace(countries={"NL"}, options={"nakordoni_api_key":"test",
                "nakordoni_privacy_accepted":True,"station_count":5},
                fuel_types=["diesel"], session=None, stopped=False, sources={}, hass=hass)
            await refresh(owner,[],(52,5),15,None)
        assert client.async_search.await_count == calls
        client.async_get_account_usage.assert_awaited_once()
