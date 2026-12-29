"""One-time transition from legacy account-backed entries."""


def migrate(data, options):
    base, overrides = dict(data), dict(options)
    current = base | overrides
    mode = current.get("provider_mode", "tankerkoenig")
    selected = current.get("provider_modes")
    if selected is None:
        selected = [mode] if mode != "auto" else (
            ["tankerkoenig"] if current.get("tankerkoenig_api_key") else [])
    if isinstance(selected, str):
        selected = [selected]
    if mode in ("tankerkoenig", "petromap") and mode in selected:
        field = mode + "_api_key"
        if current.get("api_key") and not current.get(field):
            base[field] = current["api_key"]
    for fields in (base, overrides):
        for key in list(fields):
            if "nakordoni" in key.lower() or key in (
                "token", "auth_implementation", "oauth_token", "provider_mode", "provider_modes"
            ):
                fields.pop(key)
        if mode != "auto" or "nakordoni" in selected:
            fields.pop("api_key", None)
        if isinstance(fields.get("provider_status"), dict):
            fields["provider_status"] = clean(fields["provider_status"])
    base["provider_mode"] = "auto"
    base["provider_modes"] = [p for p in ("tankerkoenig", "petromap") if p in selected]
    return base, overrides


def clean(value):
    def retired(v):
        if isinstance(v, dict):
            return v.get("provider") == "nakordoni"
        return isinstance(v, str) and "nakordoni" in v.lower()
    if isinstance(value, dict):
        return {k: clean(v) for k,v in value.items() if not retired(k) and not retired(v)}
    if isinstance(value, list):
        return [clean(v) for v in value if not retired(v)]
    return value


async def remove_legacy_state(hass, entry):
    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.storage import Store
    from .const import DOMAIN
    for bucket in ("state", "provider_status"):
        store = Store(hass, 1, f"{DOMAIN}.{bucket}.{entry.entry_id}")
        old = await store.async_load()
        if isinstance(old, dict):
            cleaned = clean(old)
            if cleaned != old:
                await store.async_save(cleaned)
    registry = er.async_get(hass)
    for suffix in ("calls_remaining", "quota_reset", "trip_pass"):
        unique = f"{entry.entry_id}_nakordoni_{suffix}"
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, unique)
        if entity_id and registry.async_get(entity_id).config_entry_id == entry.entry_id:
            registry.async_remove(entity_id)


def sync_legacy_catalog(hass):
    """Retire the unused field in the companion's shared v1.2 profile schema.

    The legacy form precomputes a second set of field names when imported.
    Only touch the known, inactive registration. Never change a live provider,
    login, configuration entry, function, or file of the companion.
    """
    import sys

    entries = hass.config_entries.async_entries("smartcamper_fuel")
    if not entries or any((entry.version, entry.minor_version) != (1, 2) for entry in entries):
        return
    flow = sys.modules.get("custom_components.smartcamper_fuel.config_flow")
    catalog = sys.modules.get("custom_components.smartcamper_fuel.providers.catalog")
    prepared = getattr(catalog, "PREPARED", None)
    if not isinstance(prepared, dict) or getattr(flow, "PREPARED", None) is not prepared:
        return
    fields = getattr(flow, "SECRET_KEYS", None)
    if not isinstance(fields, set) or "nakordoni" in getattr(catalog, "PROVIDERS", {}):
        return
    item = prepared.get("nakordoni")
    if isinstance(item, tuple) and len(item) == 3 and item[1] == ("nakordoni_key",):
        prepared.pop("nakordoni")
        fields.discard("nakordoni_key")
