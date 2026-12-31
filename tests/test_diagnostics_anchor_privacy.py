"""Version 5 contract. Earlier contracts are retained in the 0.8.x history."""
import asyncio
from types import SimpleNamespace
from mobile_fuel_stations.diagnostics import async_get_config_entry_diagnostics


def test_diagnostics_contain_only_non_identifying_fields():
    runtime = SimpleNamespace(countries={"DE"}, sources={"tankerkoenig":"ok"},
        stations=[{"latitude":1}], travel=[{"name":"hidden"}], reference_position=(1,2),
        last_update_result="ok", fuel_types=["diesel"])
    entry = SimpleNamespace(runtime_data=runtime, data={"token":"hidden"})
    assert asyncio.run(async_get_config_entry_diagnostics(None,entry)) == {
        "countries":["DE"], "sources":{"tankerkoenig":"ok"}, "station_count":1,
        "fuels":["diesel"], "last_result":"ok"}
