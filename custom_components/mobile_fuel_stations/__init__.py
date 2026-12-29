"""Mobile Fuel Stations integration."""

import json
import logging
from pathlib import Path

import voluptuous as vol

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .const import (
    CONFIG_ENTRY_VERSION,
    CONF_API_KEY,
    CONF_PETROMAP_API_KEY,
    CONF_PETROMAP_PRIVACY_ACCEPTED,
    CONF_PROVIDER_MODE,
    CONF_PROVIDER_MODES,
    CONF_FUEL_TYPE,
    CONF_FUEL_TYPES,
    CONF_FETCH_MODE,
    CONF_TANKERKOENIG_API_KEY,
    DOMAIN,
    FRONTEND_URL,
    DEFAULT_FUEL_TYPE,
    FUEL_TYPES,
    PROVIDER_AUTO,
    PROVIDER_PETROMAP,
    PROVIDER_TANKERKOENIG,
    DEFAULT_FETCH_MODE,
    FETCH_MODE_AUTOMATIC,
    FETCH_MODE_MANUAL,
)
from .coordinator import MobileFuelStationsCoordinator
from .country_resolver import load_countries
from .providers.base import FuelFallbackBlockedError, NoSuitableProviderError

PLATFORMS = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
type MobileFuelStationsConfigEntry = ConfigEntry[MobileFuelStationsCoordinator]

_FRONTEND_DIR = Path(__file__).parent / "frontend"
_LOGGER = logging.getLogger(__name__)
SERVICE_MANUAL_REFRESH = "manual_refresh"
SERVICE_SET_FETCH_MODE = "set_fetch_mode"
_SERVICE_SCHEMA = vol.Schema({vol.Required("entry_id"): cv.string})
_MODE_SERVICE_SCHEMA = vol.Schema({
    vol.Required("entry_id"): cv.string,
    vol.Required(CONF_FETCH_MODE): vol.In((FETCH_MODE_AUTOMATIC, FETCH_MODE_MANUAL)),
})


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate legacy generic credentials without losing ambiguous data."""

    if entry.version > CONFIG_ENTRY_VERSION:
        return False
    from .retired import migrate, remove_legacy_state
    data, options = migrate(entry.data, entry.options)

    # v3 keeps the old scalar key for entity compatibility and adds a
    # canonical list for multi-fuel runtime processing.
    raw_fuels = data.get(CONF_FUEL_TYPES, data.get(CONF_FUEL_TYPE, DEFAULT_FUEL_TYPE))
    if isinstance(raw_fuels, str):
        fuels = [raw_fuels]
    elif isinstance(raw_fuels, (list, tuple, set)):
        fuels = [fuel for fuel in raw_fuels if isinstance(fuel, str)]
    else:
        fuels = []
    fuels = list(dict.fromkeys(fuel for fuel in fuels if fuel in FUEL_TYPES)) or [DEFAULT_FUEL_TYPE]
    data[CONF_FUEL_TYPES] = fuels
    data[CONF_FUEL_TYPE] = fuels[0] if len(fuels) == 1 else fuels
    await remove_legacy_state(hass, entry)
    hass.config_entries.async_update_entry(
        entry, data=data, options=options, version=CONFIG_ENTRY_VERSION)
    return True


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the integration-wide frontend path once per HA instance."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if not domain_data.get("catalog_sync"):
        from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
        from homeassistant.core import callback
        from .retired import sync_legacy_catalog

        @callback
        def sync_catalog(_event):
            sync_legacy_catalog(hass)

        if hass.is_running:
            sync_catalog(None)
        else:
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, sync_catalog)
        domain_data["catalog_sync"] = True
    if not domain_data.get("europe_registered"):
        from .europe_api import register
        register(hass)
        domain_data["europe_registered"] = True
    if not domain_data.get("frontend_registered"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(f"/{DOMAIN}", str(_FRONTEND_DIR), False)]
        )
        add_extra_js_url(hass, FRONTEND_URL)
        add_extra_js_url(hass, f"/{DOMAIN}/europe-card.js?v=1.0.0a1")
        domain_data["frontend_registered"] = True
    if not domain_data.get("fetch_services_registered") and hasattr(hass, "services"):
        hass.services.async_register(
            DOMAIN, SERVICE_MANUAL_REFRESH, _async_manual_refresh_service, _SERVICE_SCHEMA
        )
        hass.services.async_register(
            DOMAIN, SERVICE_SET_FETCH_MODE, _async_set_fetch_mode_service, _MODE_SERVICE_SCHEMA
        )
        domain_data["fetch_services_registered"] = True
    return True


async def _require_admin(hass: HomeAssistant, call) -> None:
    """Require an authenticated Home Assistant administrator for control calls."""

    user_id = getattr(call.context, "user_id", None)
    user = await hass.auth.async_get_user(user_id) if user_id else None
    if user is None or not user.is_admin:
        raise HomeAssistantError("Administrator permission required")


def _entry_for_service(hass: HomeAssistant, entry_id: str) -> MobileFuelStationsConfigEntry:
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
        raise HomeAssistantError("Mobile Fuel Stations config entry is not loaded")
    return entry


async def _async_manual_refresh_service(call) -> None:
    await _require_admin(call.hass, call)
    entry = _entry_for_service(call.hass, call.data["entry_id"])
    coordinator = entry.runtime_data
    await coordinator.async_manual_refresh()


async def _async_set_fetch_mode_service(call) -> None:
    await _require_admin(call.hass, call)
    entry = _entry_for_service(call.hass, call.data["entry_id"])
    mode = call.data[CONF_FETCH_MODE]
    current = {**entry.data, **entry.options}.get(CONF_FETCH_MODE, DEFAULT_FETCH_MODE)
    if mode == current:
        return
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is not None:
        coordinator.prepare_fetch_mode_change(mode)
        if mode == FETCH_MODE_AUTOMATIC:
            call.hass.data.setdefault(DOMAIN, {}).setdefault("skip_initial_refresh", set()).add(
                entry.entry_id
            )
    options = dict(entry.options)
    options[CONF_FETCH_MODE] = mode
    call.hass.config_entries.async_update_entry(entry, options=options)


async def async_setup_entry(hass: HomeAssistant, entry: MobileFuelStationsConfigEntry) -> bool:
    try:
        await hass.async_add_executor_job(load_countries)
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as err:
        _LOGGER.warning("Offline country resolver unavailable (%s)", type(err).__name__)
    domain_data = hass.data.setdefault(DOMAIN, {})
    coordinator = MobileFuelStationsCoordinator(hass, entry)
    skip = domain_data.setdefault("skip_initial_refresh", set())
    skip_initial = entry.entry_id in skip
    skip.discard(entry.entry_id)
    if not coordinator.is_manual and not skip_initial:
        await coordinator.async_config_entry_first_refresh()
    coordinator.start()
    entry.async_on_unload(coordinator.stop)
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: MobileFuelStationsConfigEntry) -> None:
    """Reload the entry after options or credential data changes."""

    coordinator = getattr(entry, "runtime_data", None)
    old_mode = getattr(coordinator, "fetch_mode", DEFAULT_FETCH_MODE)
    new_mode = {**entry.data, **entry.options}.get(CONF_FETCH_MODE, DEFAULT_FETCH_MODE)
    if old_mode != new_mode and new_mode == FETCH_MODE_AUTOMATIC:
        hass.data.setdefault(DOMAIN, {}).setdefault("skip_initial_refresh", set()).add(
            entry.entry_id
        )

    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: MobileFuelStationsConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded and entry.runtime_data:
        entry.runtime_data.stop()
    return unloaded
