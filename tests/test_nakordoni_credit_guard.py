from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import pytest
from mobile_fuel_stations.travel import refresh
from mobile_fuel_stations.const import DOMAIN


@pytest.mark.parametrize("point",[(52,5),(52.001,5),(53,6)])
async def test_cooldown_does_not_spend_quota_or_transfer_display_to_new_position(point):
    owner=SimpleNamespace(countries={"NL"}, options={"nakordoni_api_key":"test",
            "nakordoni_privacy_accepted":True,"station_count":5},
            fuel_types=["diesel"], session=None, stopped=False, sources={},
            hass=SimpleNamespace(data={DOMAIN:{}}))
    with patch("mobile_fuel_stations.travel.NakordoniProvider") as factory, patch(
            "mobile_fuel_stations.travel.asyncio.sleep", AsyncMock()):
        client=factory.return_value
        client.async_get_account_usage=AsyncMock(return_value=SimpleNamespace(
            markets_approved=["NL"],fuel=SimpleNamespace(remaining=10)))
        client.async_search=AsyncMock(return_value=[])
        client.last_response_metadata=None
        await refresh(owner,[],(52,5),15,None)
        owner.travel.append({"country":"NL","fuel":"diesel"})
        await refresh(owner,[],point,15,None)
        assert bool(owner.travel) == (point == (52,5))
        client.async_search.assert_awaited_once()
        client.async_get_account_usage.assert_awaited_once()
