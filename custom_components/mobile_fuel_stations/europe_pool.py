"""HA-scoped public feed pool. Credentials and location queries stay private."""

from copy import copy

POOL = "mobile_fuel_stations.europe.v1"


def attach(hass, feeds, providers):
    """Reuse transport locks, retry deadlines and immutable rows across searches."""
    public = frozenset(
        pid for pid, provider in providers.items()
        if not provider.key and pid != "ro_am" and provider.storage == "open"
    )
    if POOL not in hass.data:
        hass.data[POOL] = type(feeds)(feeds.session, feeds.executor, {}, public, feeds.clock)
    shared = hass.data[POOL]
    original = feeds.fetch

    async def fetch(pid, *, point=None, radius=15, manual=False, variant=None):
        if (pid not in public or pid not in feeds.enabled or point is not None
                or variant is not None):
            return await original(pid, point=point, radius=radius,
                                  manual=manual, variant=variant)
        state = await shared.fetch(pid, manual=manual)
        # A profile pruning or refreshing its local view cannot mutate another.
        result = copy(state)
        result.headers = dict(state.headers)
        feeds.cache[pid, None] = result
        return result

    feeds.fetch = fetch
    feeds.rates = shared.rates
    feeds.shared = shared
