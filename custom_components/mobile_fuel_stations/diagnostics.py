"""Only diagnostic fields that contain no account or position details."""


async def async_get_config_entry_diagnostics(hass, entry):
    runtime = entry.runtime_data
    return {"countries": sorted(runtime.countries), "sources": dict(runtime.sources),
            "fuels": runtime.fuel_types, "station_count": len(runtime.stations),
            "last_result": runtime.last_update_result}
