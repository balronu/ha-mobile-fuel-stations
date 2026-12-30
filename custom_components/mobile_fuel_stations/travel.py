"""Short-lived foreign quotes for display only, never sent to Recorder."""
from __future__ import annotations

import asyncio
from hashlib import sha256
from time import time
from math import isfinite

from .const import DOMAIN
from .providers.base import StationSearchQuery
from .providers.nakordoni import NakordoniProvider


def gaps(owner, rows, fuel):
    return owner.countries - {"DE"} - {
        row.country_code for row in rows
        if row.fuel_type == fuel and row.price and not row.price_stale and row.is_open is not False
    }


def project(row, allowed, point, radius, now, distance):
    observed = row.price_confirmed_at or row.price_updated_at
    if not observed or not observed.tzinfo or not 0 <= now-observed.timestamp() < 7*86400:
        return None
    if (row.country_code not in allowed or row.price_stale or row.station_stale or row.fallback_used
            or not row.currency or not row.price or not isfinite(row.price) or row.price <= 0
            or row.latitude is None or row.longitude is None
            or not (-90 <= row.latitude <= 90 and -180 <= row.longitude <= 180)):
        return None
    km = distance(point, (row.latitude, row.longitude))
    if not 0 <= km <= radius:
        return None
    return dict(country=row.country_code, name=row.name or row.brand, place=row.place,
                street=row.street, fuel=row.fuel_type, currency=row.currency,
                price=row.price, distance=round(km,2), observed=observed.timestamp())


async def refresh(owner, rows, point, radius, distance):
    owner.travel = []
    options = owner.options
    key = options.get("nakordoni_api_key")
    if not key or not options.get("nakordoni_privacy_accepted"):
        return
    fuel = options.get("sort_fuel") or owner.fuel_types[0]
    missing = gaps(owner, rows, fuel)
    if not missing or fuel not in ("e10","e5","diesel") or fuel not in owner.fuel_types:
        return
    accounts = owner.hass.data[DOMAIN].setdefault("travel_accounts", {})
    account = accounts.setdefault(sha256(key.encode()).digest(), {"lock": asyncio.Lock()})
    client = NakordoniProvider(owner.session, key)
    async with account["lock"]:
        now = time()
        if now >= account.get("next_usage", 0):
            account.update(next_usage=now+900, countries=(), remaining=None)
            usage = await client.async_get_account_usage()
            account.update(countries=usage.markets_approved, remaining=usage.fuel.remaining)
        allowed = missing.intersection(account["countries"])
        if not allowed:
            owner.sources["nakordoni"] = "market_unavailable"
            return
        if account["remaining"] == 0:
            owner.sources["nakordoni"] = "quota"
            return
        if now < account.get("next_search", 0):
            cache = getattr(owner, "travel_cache", None)
            if cache and now-cache[0] < 900 and cache[1] == point and cache[2] == fuel:
                owner.travel = [item for item in cache[3] if item["country"] in allowed]
            owner.sources["nakordoni"] = "cache" if owner.travel else "cooldown"
            return
        if owner.stopped:
            return
        account["next_search"] = now+900
        if account["remaining"] is not None:
            account["remaining"] -= 1
        response = await client.async_search(StationSearchQuery(*point, radius, fuel, 20))
        meta = client.last_response_metadata
        if meta and meta.quota_remaining is not None:
            account["remaining"] = meta.quota_remaining
        if meta and meta.markets_allowed:
            allowed.intersection_update(meta.markets_allowed)
        values = [project(r, allowed, point, radius, now, distance)
                  for r in response if r.fuel_type == fuel]
        owner.travel = sorted((v for v in values if v),key=lambda v:v["distance"])[:int(options["station_count"])]
        owner.travel_cache = now, point, fuel, owner.travel
        owner.sources["nakordoni"] = "ok" if owner.travel else "empty"
