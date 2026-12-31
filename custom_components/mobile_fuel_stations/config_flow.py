"""Config and options flows."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONFIG_ENTRY_VERSION,
    CONF_API_KEY,
    CONF_PETROMAP_API_KEY,
    CONF_PETROMAP_PRIVACY_ACCEPTED,
    CONF_TANKERKOENIG_API_KEY,
    CONF_COOLDOWN,
    CONF_ADAPTIVE_UPDATES,
    CONF_FUEL_TYPE,
    CONF_FUEL_TYPES,
    CONF_FETCH_MODE,
    CONF_LOCATION_ENTITY,
    CONF_MANAGE_CREDENTIALS,
    CONF_MOVEMENT_THRESHOLD,
    CONF_MOVEMENT_UPDATES,
    CONF_RADIUS,
    CONF_STATION_COUNT,
    CONF_UPDATE_INTERVAL,
    DEFAULT_COOLDOWN,
    DEFAULT_ADAPTIVE_UPDATES,
    DEFAULT_FUEL_TYPE,
    DEFAULT_MOVEMENT_THRESHOLD,
    DEFAULT_MOVEMENT_UPDATES,
    DEFAULT_RADIUS,
    DEFAULT_STATION_COUNT,
    DEFAULT_UPDATE_INTERVAL,
    DEFAULT_FETCH_MODE,
    DEFAULT_SORT_MODE,
    FUEL_TYPES,
    FUEL_TYPE_LABELS,
    DOMAIN,
    MIN_UPDATE_INTERVAL,
    MAX_API_RADIUS_KM,
    CONF_PROVIDER_MODE,
    CONF_PROVIDER_MODES,
    CONF_PROVIDER_STATUS,
    CONF_SORT_FUEL,
    CONF_SORT_MODE,
    PROVIDER_AUTO,
    PROVIDER_PETROMAP,
    PROVIDER_TANKERKOENIG,
    FETCH_MODE_AUTOMATIC,
    FETCH_MODE_MANUAL,
)
def _schema(
    defaults: dict[str, Any], include_key: bool, include_provider: bool = False,
    include_credentials_management: bool = False, include_sorting: bool = True,
) -> vol.Schema:
    schema: dict[Any, Any] = {}
    radius_default = min(float(defaults.get(CONF_RADIUS, DEFAULT_RADIUS)), MAX_API_RADIUS_KM)
    schema.update(
        {
            vol.Required(CONF_LOCATION_ENTITY, default=defaults.get(CONF_LOCATION_ENTITY, "")): selector.EntitySelector(
                selector.EntitySelectorConfig(domain=["device_tracker", "sensor", "zone", "person"])
            ),
            vol.Required(CONF_RADIUS, default=radius_default): vol.All(
                vol.Coerce(float), vol.Range(min=1, max=MAX_API_RADIUS_KM)
            ),
            # allowing the selector to return multiple fuel types.
            vol.Required(
                CONF_FUEL_TYPE,
                default=_normalize_fuel_types(
                    defaults.get(CONF_FUEL_TYPES, defaults.get(CONF_FUEL_TYPE, DEFAULT_FUEL_TYPE))
                ),
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[{"value": fuel, "label": label} for fuel, label in FUEL_TYPE_LABELS.items() if fuel in ("diesel","e5","e10")],
                    multiple=True,
                    translation_key=CONF_FUEL_TYPE,
                )
            ),
            vol.Required(CONF_STATION_COUNT, default=defaults.get(CONF_STATION_COUNT, DEFAULT_STATION_COUNT)): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=1, max=10, step=1, mode=selector.NumberSelectorMode.SLIDER
                )
            ),
            vol.Required(CONF_UPDATE_INTERVAL, default=defaults.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)): vol.All(
                vol.Coerce(int), vol.Range(min=MIN_UPDATE_INTERVAL, max=1440)
            ),
            vol.Required(
                CONF_FETCH_MODE, default=defaults.get(CONF_FETCH_MODE, DEFAULT_FETCH_MODE)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[FETCH_MODE_AUTOMATIC, FETCH_MODE_MANUAL],
                    translation_key=CONF_FETCH_MODE,
                )
            ),
            vol.Required(CONF_MOVEMENT_UPDATES, default=defaults.get(CONF_MOVEMENT_UPDATES, DEFAULT_MOVEMENT_UPDATES)): bool,
            vol.Required(CONF_MOVEMENT_THRESHOLD, default=defaults.get(CONF_MOVEMENT_THRESHOLD, DEFAULT_MOVEMENT_THRESHOLD)): vol.All(
                vol.Coerce(float), vol.Range(min=0.1, max=100)
            ),
            vol.Required(CONF_COOLDOWN, default=defaults.get(CONF_COOLDOWN, DEFAULT_COOLDOWN)): vol.All(
                vol.Coerce(int), vol.Range(min=5, max=1440)
            ),
            vol.Required(
                CONF_ADAPTIVE_UPDATES,
                default=defaults.get(CONF_ADAPTIVE_UPDATES, DEFAULT_ADAPTIVE_UPDATES),
            ): bool,
        }
    )
    if include_sorting:
        schema.update(_sorting_schema(defaults))
    return vol.Schema(schema)


def _sorting_schema(defaults: dict[str, Any]) -> dict[Any, Any]:
    """Build sorting fields after the selected fuels are known."""

    selected_fuels = _normalize_fuel_types(
        defaults.get(CONF_FUEL_TYPES, defaults.get(CONF_FUEL_TYPE, DEFAULT_FUEL_TYPE))
    )
    sort_fuel_default = defaults.get(CONF_SORT_FUEL, selected_fuels[0])
    if sort_fuel_default not in selected_fuels:
        sort_fuel_default = selected_fuels[0]
    return {
        vol.Required(CONF_SORT_MODE, default=defaults.get(CONF_SORT_MODE, DEFAULT_SORT_MODE)): selector.SelectSelector(
            selector.SelectSelectorConfig(options=["distance", "price"], translation_key=CONF_SORT_MODE)
        ),
        vol.Required(CONF_SORT_FUEL, default=sort_fuel_default): selector.SelectSelector(
            selector.SelectSelectorConfig(options=list(dict.fromkeys([*selected_fuels,"diesel","e10","e5"])), translation_key=CONF_SORT_FUEL)
        ),
    }


def _normalize_fuel_types(value: object) -> list[str]:
    """Normalize legacy scalar and new multi-select values."""

    values = [value] if isinstance(value, str) else value if isinstance(value, (list, tuple, set)) else []
    result: list[str] = []
    for fuel in values:
        if isinstance(fuel, str) and fuel in FUEL_TYPES and fuel not in result:
            result.append(fuel)
    return result or [DEFAULT_FUEL_TYPE]


def _stored_fuel_value(value: object) -> str | list[str]:
    """Store one fuel as the legacy scalar, multiple fuels as a list."""

    fuels = _normalize_fuel_types(value)
    return fuels[0] if len(fuels) == 1 else fuels


def _normalize_sorting_input(values: dict[str, Any]) -> dict[str, Any]:
    """Keep the stored price-sort fuel valid for the selected fuels."""

    normalized = dict(values)
    selected_fuels = _normalize_fuel_types(
        normalized.get(CONF_FUEL_TYPES, normalized.get(CONF_FUEL_TYPE))
    )
    normalized[CONF_SORT_MODE] = normalized.get(CONF_SORT_MODE, DEFAULT_SORT_MODE)
    if normalized[CONF_SORT_MODE] not in ("distance", "price"):
        normalized[CONF_SORT_MODE] = DEFAULT_SORT_MODE
    if len(selected_fuels) == 1 or normalized.get(CONF_SORT_FUEL) not in selected_fuels:
        normalized[CONF_SORT_FUEL] = selected_fuels[0]
    return normalized


PROVIDER_LINKS = {
    "nakordoni_url": "https://nakordoni.eu/en/developers/signup",
    "terms_url": "https://nakordoni.eu/en/p/developer_api_terms",
    "tankerkoenig_url": "https://onboarding.tankerkoenig.de/",
    "petromap_url": "https://developer.petromap.eu/get-started",
    "mapapump_url": "https://mapapump.cz/api-dokumentace",
    "uk_url": "https://www.gov.uk/guidance/access-the-latest-fuel-prices-and-forecourt-data-via-api-or-email"
}


def form(current):
    return _schema(current, False).extend({
        vol.Optional(CONF_TANKERKOENIG_API_KEY): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
        vol.Optional("nakordoni_api_key"): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
        vol.Required("nakordoni_privacy_accepted", default=bool(
            current.get("nakordoni_privacy_accepted") and current.get("nakordoni_api_key")
        )): selector.BooleanSelector(),
        vol.Optional(CONF_PETROMAP_API_KEY): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
        vol.Required(CONF_PETROMAP_PRIVACY_ACCEPTED, default=bool(
            current.get(CONF_PETROMAP_PRIVACY_ACCEPTED)
            and PROVIDER_PETROMAP in current.get(CONF_PROVIDER_MODES, ())
        )): selector.BooleanSelector(),
    })


def settings(current, values):
    fields = dict(values)
    key = fields.pop(CONF_TANKERKOENIG_API_KEY, "").strip()
    if key:
        fields[CONF_TANKERKOENIG_API_KEY] = key
    # Keep prior opt-outs private until a key is explicitly supplied again.
    active = PROVIDER_TANKERKOENIG in current.get(CONF_PROVIDER_MODES, (PROVIDER_TANKERKOENIG,))
    selected = [PROVIDER_TANKERKOENIG] if key or (active and current.get(CONF_TANKERKOENIG_API_KEY)) else []
    travel_key = (fields.pop("nakordoni_api_key", "") or "").strip()
    if travel_key:
        fields["nakordoni_api_key"] = travel_key
    if fields.get("nakordoni_privacy_accepted") and (travel_key or current.get("nakordoni_api_key")):
        selected.append("nakordoni")
    else:
        fields["nakordoni_privacy_accepted"] = False
    at_key = fields.pop(CONF_PETROMAP_API_KEY, "").strip()
    if at_key:
        fields[CONF_PETROMAP_API_KEY] = at_key
    if fields.get(CONF_PETROMAP_PRIVACY_ACCEPTED) and (at_key or current.get(CONF_PETROMAP_API_KEY)):
        selected.append(PROVIDER_PETROMAP)
    fields[CONF_PROVIDER_MODES] = selected
    fields[CONF_PROVIDER_MODE] = PROVIDER_AUTO
    fields[CONF_FUEL_TYPES] = _normalize_fuel_types(fields[CONF_FUEL_TYPE])
    fields[CONF_FUEL_TYPE] = _stored_fuel_value(fields[CONF_FUEL_TYPES])
    return _normalize_sorting_input(fields)


class MobileFuelStationsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = CONFIG_ENTRY_VERSION

    async def async_step_user(self, user_input=None):
        if user_input and user_input.get(CONF_FUEL_TYPE):
            data = settings({}, user_input)
            await self.async_set_unique_id(
                f"{data[CONF_LOCATION_ENTITY]}_{'-'.join(data[CONF_FUEL_TYPES])}"
            )
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=f"Mobile Fuel Stations ({data[CONF_LOCATION_ENTITY]})", data=data)
        return self.async_show_form(step_id="user", data_schema=form({}),
                                    description_placeholders=PROVIDER_LINKS.copy(),
                                    errors={"base":"invalid_fuel"} if user_input else {})

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return MobileFuelStationsOptionsFlow()


class MobileFuelStationsOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        entry = self.config_entry
        current = {**entry.data, **entry.options}
        if user_input and user_input.get(CONF_FUEL_TYPE):
            values = settings(current, user_input)
            return self.async_create_entry(title="", data={**entry.options, **values})
        return self.async_show_form(step_id="init", data_schema=form(current),
                                    description_placeholders=PROVIDER_LINKS.copy(),
                                    errors={"base":"invalid_fuel"} if user_input else {})
