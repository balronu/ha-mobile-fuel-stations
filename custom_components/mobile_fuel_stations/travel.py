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
    """Match station quotes per fuel and country. References never count."""
    covered = {country for country, grade in getattr(owner,"free_display",()) if grade == fuel}
    for row in rows:
        if (row.fuel_type == fuel and row.price and isfinite(row.price) and row.price > 0
                and not row.price_stale and row.is_open is not False
                and not getattr(row,"station_stale",False) and not getattr(row,"fallback_used",False)):
            covered.add(row.country_code)
    return owner.countries - {"DE"} - covered


def missing_grades(owner, rows):
    preferred = owner.options.get("sort_fuel")
    ordered = sorted(dict.fromkeys(owner.fuel_types), key=lambda f: f != preferred)
    return {f: missing for f in ordered if f in ("diesel","e5","e10")
            and (missing := gaps(owner,rows,f))}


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
    missing = missing_grades(owner, rows)
    if not missing:
        owner.travel_cache = None
        return
    accounts = owner.hass.data[DOMAIN].setdefault("travel_accounts", {})
    account = accounts.setdefault(sha256(key.encode()).digest(), {"lock": asyncio.Lock(), "due": {}})
    client = NakordoniProvider(owner.session, key)
    async with account["lock"]:
        now = time()
        if now >= account.get("next_usage", 0):
            account.update(next_usage=now+900, countries=(), remaining=None)
            usage = await client.async_get_account_usage()
            account.update(next_request=time()+1.1)
            account.update(countries=usage.markets_approved, remaining=usage.fuel.remaining)
        cache = getattr(owner,"travel_cache",None)
        previous = cache[3] if cache and cache[1] == point and 0 <= now-cache[0] < 900 else []
        stamp = now
        status = "market_unavailable"
        for fuel, countries in missing.items():
            allowed = countries.intersection(account["countries"])
            if not allowed or owner.stopped:
                continue
            if now < account["due"].get(fuel,0):
                saved = [item for item in previous
                         if item["country"] in allowed and item["fuel"] == fuel]
                if saved:
                    stamp = min(stamp,cache[0])
                    owner.travel.extend(saved)
                status = "cooldown"
                continue
            if account["remaining"] == 0:
                status = "quota"
                break
            # Space calls for accounts that permit just one request per second.
            await asyncio.sleep(max(0,account.get("next_request",0)-time()))
            if owner.stopped:
                return
            account.update(next_request=time()+1.1)
            account["due"][fuel] = time()+900
            if account["remaining"] is not None:
                account["remaining"] -= 1
            try:
                response = await client.async_search(StationSearchQuery(*point,radius,fuel,20))
            except Exception as exc:
                status = type(exc).__name__
                if status in ("ProviderRateLimitError","ProviderAuthError"):
                    break
                continue
            meta = client.last_response_metadata
            if meta and meta.quota_remaining is not None:
                account["remaining"] = meta.quota_remaining
            if meta and meta.markets_allowed:
                allowed.intersection_update(meta.markets_allowed)
            values = [project(r,allowed,point,radius,time(),distance)
                      for r in response if r.fuel_type == fuel]
            valid = sorted((v for v in values if v),key=lambda v:v["distance"])
            for country in sorted(allowed):
                owner.travel.extend([v for v in valid if v["country"] == country][:int(options["station_count"])])
            status = "empty"
        owner.travel_cache = stamp,point,None,owner.travel
        owner.sources["nakordoni"] = "ok" if owner.travel else status
