"""Read-only, admin-only preview. Never sends a vehicle position to a feed."""

from importlib.util import find_spec
from time import time

import voluptuous as vol
from homeassistant.components import websocket_api as ws
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN


def register(hass):
    ws.async_register_command(hass, search)
    ws.async_register_command(hass, travel_quotes)


@ws.websocket_command({
    vol.Required("type"): "mobile_fuel_stations/europe",
    vol.Required("location"): vol.Match(r"^(device_tracker|zone|person)\.[a-z0-9_]+$"),
    vol.Required("grade"): vol.In(["B7", "E10", "E5"]),
    vol.Optional("radius", default=15): vol.All(int, vol.Range(min=1, max=25)),
    vol.Optional("county", default=""): vol.Match(r"^[a-z0-9-]{0,40}$"),
    vol.Optional("providers"): [str],
})
@ws.async_response
async def search(hass, connection, msg):
    if not connection.user.is_admin:
        connection.send_error(msg["id"], "unauthorized", "Administrator erforderlich")
        return
    if find_spec(__package__ + ".europe") is None:
        from .country_search import existing
        match = existing(hass,msg["location"],msg["grade"],msg["radius"])
        if not match:
            connection.send_error(msg["id"], "no_data", "Kein aktuelles passendes Europa-Profil")
            return
        profile,view = match
        countries = profile["countries"]
        selected = msg.get("providers")
        rows = [r for r in profile["rows"] if selected is None or r["provider"] in selected]
        refs = [r for r in view["references"] if r["country"] in countries
                and (selected is None or r["provider"] in selected)]
        used = {r["provider"] for r in rows+refs}
        connection.send_result(msg["id"], {
            "valid":True,"countries":countries,"rows":rows,"references":refs,
            "generated":view["generated"], "sources":{pid:info["status"]
            for pid,info in view["providers"].items() if pid in used}})
        return
    from .europe.market import EuropeanMarket
    from .europe.providers.catalog import DEFAULT_PROVIDERS, PROVIDERS
    from .europe.local import offers

    entity = msg["location"]
    if hass.states.get(entity) is None:
        connection.send_error(msg["id"], "missing_location", "Standort fehlt")
        return
    selected = set(msg.get("providers", DEFAULT_PROVIDERS)) & set(DEFAULT_PROVIDERS)
    # German prices come exclusively from the existing vehicle searches.
    options = {"providers": sorted(selected), "preview_radius": msg["radius"],
               "ro_county": msg["county"]}
    grade = msg["grade"]
    market = EuropeanMarket(hass, async_get_clientsession(hass), options,
                            {"preview": (grade, entity)})
    now = time()
    entries = hass.config_entries.async_entries(DOMAIN)
    try:
        await market.refresh(now, local_quotes={"preview": offers(entries, grade, now)})
        view = market.view()
    except Exception:
        connection.send_error(msg["id"], "market_error", "Europa-Abfrage fehlgeschlagen")
        return
    profile = view["profiles"]["preview"]
    countries = profile["countries"]
    connection.send_result(msg["id"], {
        "valid": profile["valid_location"], "countries": countries,
        "rows": profile["rows"], "generated": view["generated"],
        "references": [r for r in view["references"] if r["country"] in countries],
        "sources": {k: v["status"] for k, v in view["providers"].items()
                    if (k in selected and PROVIDERS[k].countries.intersection(countries)
                    and k != "de_tk") or k == "de_local"},
    })


@ws.websocket_command({
    vol.Required("type"): "mobile_fuel_stations/travel",
    vol.Required("entity"): vol.Match(r"^sensor\.[a-z0-9_]+$"),
})
@ws.async_response
async def travel_quotes(hass, connection, msg):
    """Only serve the current overview's own location. No outbound calls."""
    from homeassistant.helpers import entity_registry as er
    from homeassistant.auth.permissions.const import POLICY_READ
    entity = msg["entity"]
    if not connection.user.permissions.check_entity(entity, POLICY_READ):
        connection.send_error(msg["id"], "unauthorized", "No access")
        return
    record = er.async_get(hass).async_get(entity)
    if not record or record.platform != DOMAIN or not entity.endswith("_nearby_stations"):
        connection.send_error(msg["id"], "invalid_entity", "Unknown overview")
        return
    entry = hass.config_entries.async_get_entry(record.config_entry_id)
    owner = getattr(entry, "runtime_data", None)
    cache = getattr(owner, "travel_cache", None)
    now = time()
    rows = []
    if cache and 0 <= now-cache[0] < 900 and not owner.stopped and not owner.data_stale:
        rows = [item for item in owner.travel if 0 <= now-item["observed"] < 7*86400]
    connection.send_result(msg["id"], {"rows": rows, "ttl": max(0,cache[0]+900-now) if rows else 0})
