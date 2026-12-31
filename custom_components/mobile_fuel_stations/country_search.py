"""Country-aware station lookup, without importing private installation data."""
import asyncio
from datetime import datetime, timezone
from dataclasses import replace
from time import time

from .country_policy import GRADES, route
from .providers import create_provider
from .providers.base import Station, StationSearchQuery, ProviderError


async def search_local(owner, provider, point, radius):
    target = "DE" if provider == "tankerkoenig" else "AT"
    if provider not in route(owner.countries, owner.options):
        return []
    key = (provider, tuple(owner.fuel_types))
    now = time()
    previous = owner.transport.get(key)
    if previous and now < previous[0]:
        if previous[1] == point and now - previous[2] <= 900:
            owner.sources[provider] = "cache"
            return previous[3]
        owner.sources[provider] = "cooldown"
        return []
    client = create_provider(owner.session, owner.options | {"provider_mode":provider})
    german = [f for f in owner.fuel_types if f in GRADES]
    fuels = (["all"] if len(german) > 1 else german) if target == "DE" else [f for f in owner.fuel_types if f in ("diesel","e5")]
    rows = []
    owner.transport[key] = (now+300, None, now, [])
    try:
        for fuel in fuels:
            batch = await client.async_search(StationSearchQuery(*point, radius, fuel))
            for item in batch:
                if item.country_code != target or item.fuel_type not in owner.fuel_types:
                    continue
                if not item.station_id or item.price is None or item.price <= 0 or item.price_stale:
                    continue
                if item.fallback_used or item.distance is None or not 0 <= item.distance <= radius:
                    continue
                rows.append(replace(item, price_confirmed_at=datetime.fromtimestamp(now, timezone.utc)))
    except ProviderError as error:
        retry = getattr(error, "retry_after", 0) or 0
        owner.transport[key] = (now+max(300,retry),None,now,[])
        diagnostic = getattr(error, "diagnostics", None)
        code = getattr(diagnostic, "http_status", None)
        owner.sources[provider] = type(error).__name__ + (f" HTTP {code}" if isinstance(code, int) else "")
        return []
    owner.sources[provider] = "ok" if rows else "empty"
    owner.transport[key] = (now+300, point, now, rows)
    return rows


def existing(hass, entity, grade, radius):
    fuel = next((name for name, value in GRADES.items() if value == grade), None)
    if fuel not in ("diesel", "e10"):
        return None
    for entry in hass.config_entries.async_loaded_entries("smartcamper_fuel"):
        market = getattr(entry.runtime_data, "market", None)
        if market is None or not callable(getattr(market,"view",None)):
            continue
        if market.options.get(fuel+"_location") != entity:
            continue
        if float(market.options.get(fuel+"_radius",15)) != float(radius):
            continue
        view = market.view()
        profile = view.get("profiles",{}).get(fuel,{})
        if not profile.get("valid_location") or not 0 <= time()-view.get("generated",0) < 360:
            continue
        return profile, view
    return None


FREE_PROVIDERS = {"fr_dgccrf", "fr_json", "es_miteco", "it_mimit", "si_nap",
                  "dk_ok", "dk_oil", "dk_shell", "ro_am"}


def existing_rows(owner,radius):
    batches = []
    for fuel in owner.fuel_types:
        matched = existing(owner.hass,owner.options["location_entity"],GRADES.get(fuel),radius)
        if not matched:
            continue
        profile, view = matched
        for row in profile["rows"]:
            if (row["country"] == "DE" or row["country"] not in owner.countries
                    or row["provider"] not in FREE_PROVIDERS
                    or row["grade"] != GRADES[fuel] or row["storage"] not in ("open","live")
                    or row["stale"] or not 0 <= row["distance"] <= radius or row["service"]
                    or not row.get("amount") or row["amount"] <= 0 or not row.get("currency")):
                continue
            owner.sources[row["provider"]] = "cache"
            if row["storage"] == "live":
                # These quotes remain exclusively in the companion's Europe dialog.
                if row["open"] is not False:
                    owner.free_display.add((row["country"], fuel))
                continue
            batches.append(Station(row["id"],row["name"],"",row["amount"],row["distance"],
                row["open"],row["address"],"","","",*row["location"],currency=row["currency"],
                country_code=row["country"],provider=row["provider"],fuel_type=fuel,
                requested_fuel=fuel,price_updated_at=datetime.fromtimestamp(row["observed"],timezone.utc)))
    return batches


async def collect(owner, point, radius):
    from .public_prices import FEEDS, national
    results = []
    owner.free_display = set()
    if owner.countries.intersection({"FR","ES","IT","SI","DK","RO"}):
        try:
            results = existing_rows(owner,radius)
        except (AttributeError, KeyError, TypeError, ValueError):
            owner.sources["local"] = "incompatible"
    local = route(owner.countries,owner.options)
    if owner.options.get("nakordoni_api_key") and owner.options.get("nakordoni_privacy_accepted"):
        local.discard("petromap")
    jobs = {p:search_local(owner,p,point,radius) for p in sorted(local)}
    for country in owner.countries.intersection(FEEDS):
        if not set(owner.fuel_types).issubset({s.fuel_type for s in results if s.country_code == country and s.is_open is not False}):
            jobs[FEEDS[country][0]] = national(owner,country,point,radius)
    batches = await asyncio.gather(*jobs.values(), return_exceptions=True)
    for key,batch in zip(jobs,batches,strict=True):
        if isinstance(batch,asyncio.CancelledError):
            raise batch
        if isinstance(batch,Exception):
            owner.sources[key] = type(batch).__name__
        elif batch:
            replaced = {(s.country_code,s.fuel_type) for s in batch}
            results = [s for s in results if (s.country_code,s.fuel_type) not in replaced]
            results.extend(batch)
    return results
