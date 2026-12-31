"""Provider filtering, failover, throttling and lifecycle on the v5 API."""
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch
import pytest
from mobile_fuel_stations.country_search import search_local, collect
from mobile_fuel_stations.coordinator import MobileFuelStationsCoordinator as Coordinator
from mobile_fuel_stations.providers.base import Station, ProviderTimeoutError


def owner(fuel="diesel"):
    return SimpleNamespace(countries={"AT"}, options={"petromap_api_key":"test",
        "provider_modes":["petromap"], "petromap_privacy_accepted":True},
        fuel_types=[fuel], session=None, transport={}, sources={})


def station(fuel):
    return Station("id", "Demo", "Brand", 1.8, 1.0, True,
        "Street", "1", "12345", "Town", 48.2, 16.3,
        country_code="AT",fuel_type=fuel,provider="petromap")


@pytest.mark.parametrize("fuel", ["diesel","e5","e10"])
@pytest.mark.parametrize("changes", [{},{"country_code":"DE"},{"price":0},{"price_stale":True},
    {"distance":16},{"distance":-1},{"distance":None},{"fallback_used":True},{"station_id":""},
    {"fuel_type":"lpg"}])
async def test_exact_fuels_and_valid_stations_only(fuel,changes):
    ctx = owner(fuel)
    item = replace(station(fuel), **changes)
    with patch("mobile_fuel_stations.country_search.create_provider") as factory:
        query = factory.return_value.async_search = AsyncMock(return_value=[item])
        result = await collect(ctx,(48.2,16.3),15)
        assert bool(result) == (not changes and fuel != "e10")
        assert query.await_count == int(fuel != "e10")
        if query.await_count:
            assert query.await_args.args[0].fuel_type == fuel
        assert await collect(ctx,(48.2,16.3),15) == result
        assert not await collect(ctx,(49,16),15)
        assert query.await_count == int(fuel != "e10")


@pytest.mark.parametrize("country,consent,travel", [("DE",True,False),("AT",False,False),("AT",True,True)])
async def test_no_unapproved_position_requests(country,consent,travel):
    ctx=owner()
    ctx.countries={country}
    ctx.options.update(petromap_privacy_accepted=consent,nakordoni_api_key="test",
                       nakordoni_privacy_accepted=travel)
    with patch("mobile_fuel_stations.country_search.create_provider") as factory:
        assert not await collect(ctx,(48.2,16.3),15)
        factory.assert_not_called()


async def test_transient_failure_has_cooldown_without_fabricated_prices():
    ctx=owner()
    with patch("mobile_fuel_stations.country_search.create_provider") as factory:
        query = factory.return_value.async_search = AsyncMock(side_effect=ProviderTimeoutError("timeout"))
        assert not await search_local(ctx,"petromap",(48,16),15)
        assert ctx.sources["petromap"] == "ProviderTimeoutError"
        assert not await search_local(ctx,"petromap",(48,16),15)
        assert ctx.sources["petromap"] == "cooldown"
        query.assert_awaited_once()


@pytest.mark.parametrize("manual,stopped",[(True,False),(False,True),(False,False)])
async def test_no_gps_retry_and_stop(manual, stopped):
    ctx=object.__new__(Coordinator)
    ctx.is_manual,ctx.stopped,ctx.retries=manual,stopped,0
    ctx.hass=Mock()
    ctx.retry_cancel=ctx.unsubscribe=None
    ctx.async_request_refresh=AsyncMock()
    with patch("mobile_fuel_stations.coordinator.async_call_later") as later:
        assert ctx.clear("no_location") is None
        ctx._retry()
        assert ctx.data_stale and ctx.reference_position is None and not ctx.travel
        assert later.call_count == int(not manual and not stopped)
        ctx.stop()
        await ctx._retry_ready(None)
        ctx.async_request_refresh.assert_not_called()


@pytest.mark.parametrize("reason",["location_changed","no_country","no_matching_source"])
def test_clear_invalidates_all_previous_offers(reason):
    ctx=object.__new__(Coordinator)
    ctx.is_manual=True
    ctx.stations=ctx.travel=[station("diesel")]
    ctx.clear(reason)
    assert ctx.last_update_result == reason and ctx.data_stale
    assert not ctx.stations and not ctx.travel and not ctx.cheapest_stations
    assert ctx.travel_cache is None and ctx.nearest_station is None
