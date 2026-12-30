"""One automatic, country-aware search per configured location."""
from __future__ import annotations

import logging
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from math import asin, cos, isfinite, radians, sin, sqrt
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event, async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .api import cheapest_by_fuel, merge_stations, nearest_station, sort_stations
from .const import (DOMAIN, ADAPTIVE_CITY_INTERVAL, ADAPTIVE_COUNTRY_ROAD_INTERVAL,
                    ADAPTIVE_MOTORWAY_INTERVAL, ADAPTIVE_STATIONARY_INTERVAL)
from .country_policy import markets
from .country_resolver import load_countries
from .country_search import collect
from .travel import refresh as refresh_travel

_LOGGER = logging.getLogger(__name__)
_MAX_GPS_AGE = timedelta(minutes=10)
_MAX_GPS_ACCURACY_METERS = 1000.0
_MAX_PLAUSIBLE_SPEED_KMH = 200.0

@dataclass(slots=True, frozen=True)
class GpsSample:
    """Validated tracker position used for adaptive scheduling."""

    position: tuple[float, float]
    observed_at: datetime
    accuracy_m: float | None
    speed_kmh: float | None


def _state_timestamp(state: Any) -> datetime | None:
    """Return the freshest HA state timestamp available on a test/live state."""

    for name in ("last_reported", "last_updated", "last_changed"):
        value = getattr(state, name, None)
        if isinstance(value, datetime):
            return value if value.tzinfo else value.astimezone()
    return None


def _numeric_attribute(attributes: dict[str, Any], *names: str) -> float | None:
    for name in names:
        value = attributes.get(name)
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            continue
        if isfinite(parsed):
            return parsed
    return None


def _gps_sample(
    hass: HomeAssistant,
    entity_id: str,
    *,
    now: datetime | None = None,
    previous: GpsSample | None = None,
) -> GpsSample | None:
    """Read and validate one tracker sample without logging private coordinates."""

    states = getattr(hass, "states", None)
    if states is None:
        return None
    state = states.get(entity_id)
    if state is None or state.state in ("unknown", "unavailable"):
        return None
    attributes = getattr(state, "attributes", {})
    try:
        latitude = float(attributes.get("latitude"))
        longitude = float(attributes.get("longitude"))
    except (TypeError, ValueError):
        return None
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return None
    accuracy = _numeric_attribute(attributes, "gps_accuracy", "accuracy")
    if accuracy is not None and (accuracy < 0 or accuracy > _MAX_GPS_ACCURACY_METERS):
        return None
    observed_at = _state_timestamp(state) or now or datetime.now().astimezone()
    current = now or datetime.now().astimezone()
    age = (current - observed_at).total_seconds()
    if not entity_id.startswith("zone.") and (age < -30 or age > _MAX_GPS_AGE.total_seconds()):
        return None
    speed = _numeric_attribute(attributes, "speed_kmh", "speed", "velocity")
    unit = str(attributes.get("speed_unit", "km/h")).lower()
    if speed is not None and "mph" in unit:
        speed *= 1.609344
    if speed is not None and (speed < 0 or speed > _MAX_PLAUSIBLE_SPEED_KMH):
        speed = None
    sample = GpsSample((latitude, longitude), observed_at, accuracy, speed)
    if sample.speed_kmh is None and previous is not None:
        elapsed = (sample.observed_at - previous.observed_at).total_seconds()
        if elapsed >= 5:
            derived = haversine_km(previous.position, sample.position) / (elapsed / 3600)
            if isfinite(derived) and 0 <= derived <= _MAX_PLAUSIBLE_SPEED_KMH:
                sample = replace(sample, speed_kmh=derived)
    return sample


def haversine_km(first: tuple[float, float], second: tuple[float, float]) -> float:
    """Return geodesic distance between two WGS84 coordinate pairs."""

    lat1, lon1 = map(radians, first)
    lat2, lon2 = map(radians, second)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371.0088 * 2 * asin(sqrt(a))

class MobileFuelStationsCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        self.config = self.options = {**entry.data, **entry.options}
        self.fetch_mode = self.options.get("fetch_mode","automatic")
        self.is_manual = self.fetch_mode == "manual"
        interval = timedelta(minutes=max(5,int(self.options.get("update_interval",15))))
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
                         update_interval=None if self.is_manual else interval)
        self.travel = []
        self.session = async_get_clientsession(hass)
        self.provider_modes = self.options.get("provider_modes",())
        fuels = self.options.get("fuel_types") or self.options.get("fuel_type","diesel")
        self.fuel_types = [fuels] if isinstance(fuels,str) else fuels
        self.adaptive_updates_enabled = self.options.get("adaptive_updates",False)
        self.transport, self.sources, self.countries = {}, {}, set()
        self.stations, self.cheapest_stations = [], {}
        self.market = self.reference_position = self.last_gps_sample = None
        self.nearest_station = self.cheapest_station = self._cache_provider = None
        self.last_successful_update = self.last_update_attempt = None
        self.data_stale = self.stopped = False
        self.last_update_result = "waiting"
        self.unsubscribe = None
        self.retry_cancel = None
        self.retries = 0

    def _retry(self):
        if self.is_manual or self.stopped or self.retry_cancel or self.retries >= 5:
            return
        delay = (12, 30, 60, 120, 300)[self.retries]
        self.retries += 1
        self.retry_cancel = async_call_later(self.hass, delay, self._retry_ready)

    async def _retry_ready(self, _now):
        self.retry_cancel = None
        if not self.stopped and not self.is_manual and self.data_stale:
            await self.async_request_refresh()

    def start(self):
        if not self.is_manual and self.options.get("movement_updates", True):
            self.unsubscribe = async_track_state_change_event(
                self.hass,[self.options["location_entity"]],self._movement)

    def stop(self):
        self.stopped = True
        if self.retry_cancel:
            self.retry_cancel()
            self.retry_cancel = None
        if self.unsubscribe:
            self.unsubscribe()
            self.unsubscribe = None

    def prepare_fetch_mode_change(self, mode):
        if mode == "manual":
            self.stop()

    async def async_manual_refresh(self):
        if not self.stopped:
            await self.async_refresh()

    async def _movement(self,event):
        if self.stopped or self.is_manual:
            return
        if self.last_update_result == 'no_location' and self.sample():
            await self.async_request_refresh()
            return
        if self.last_update_attempt and (datetime.now().astimezone()-self.last_update_attempt).total_seconds() < 60*self.options.get("cooldown",5):
            return
        km = self.current_distance_km
        if km is None or km >= self.options.get("movement_threshold",2):
            await self.async_request_refresh()

    def sample(self):
        return _gps_sample(self.hass,self.options["location_entity"],previous=self.last_gps_sample)

    @property
    def current_distance_km(self):
        fix = self.sample()
        return haversine_km(self.reference_position,fix.position) if fix and self.reference_position else None

    @property
    def data_age_seconds(self):
        if self.last_successful_update:
            return (datetime.now().astimezone()-self.last_successful_update).total_seconds()
        return None

    @property
    def diagnostic_manual_refresh_available(self):
        return not self.stopped

    @staticmethod
    def _adaptive_interval(speed_kmh: float | None) -> timedelta:
        if speed_kmh is None or speed_kmh <= 0:
            return ADAPTIVE_STATIONARY_INTERVAL
        if speed_kmh <= 30:
            return ADAPTIVE_CITY_INTERVAL
        if speed_kmh <= 70:
            return ADAPTIVE_COUNTRY_ROAD_INTERVAL
        return ADAPTIVE_MOTORWAY_INTERVAL

    def clear(self, reason):
        self.travel = []
        self.travel_cache = None
        self.stations = []
        self.nearest_station = self.cheapest_station = self._cache_provider = None
        self.cheapest_stations = {}
        self.reference_position = None
        self.data_stale = True
        self.last_update_result = reason
        if reason in ("no_location", "location_changed"):
            self._retry()
        return None

    async def _async_update_data(self):
        self.last_update_attempt = datetime.now().astimezone()
        self.sources, self.countries = {}, set()
        fix = self.sample()
        if self.stopped or not fix or fix.position == (0,0):
            return self.clear("no_location")
        self.last_gps_sample = fix
        if self.adaptive_updates_enabled and not self.is_manual:
            self.update_interval = self._adaptive_interval(fix.speed_kmh)
        radius = min(25,max(1,float(self.options["radius"])))
        self.countries = await self.hass.async_add_executor_job(
            lambda: markets(load_countries(),fix.position,radius))
        if not self.countries or self.stopped:
            return self.clear("no_country")
        rows = await collect(self,fix.position,radius)
        try:
            await refresh_travel(self, rows, fix.position, radius, haversine_km)
        except Exception as exc:
            self.travel = []
            self.sources["nakordoni"] = type(exc).__name__
        current = self.sample()
        if self.stopped or not current or haversine_km(fix.position,current.position) > .8:
            return self.clear("location_changed")
        if not rows and not any(s in ("ok","empty","cache") for s in self.sources.values()):
            return self.clear("no_matching_source")
        self.reference_position = fix.position
        self.stations = sort_stations(merge_stations(rows),int(self.options["station_count"]),
            mode=self.options.get("sort_mode","distance"),
            fuel=self.options.get("sort_fuel",self.fuel_types[0]))
        self.nearest_station = nearest_station(self.stations)
        self.cheapest_stations = cheapest_by_fuel(self.stations)
        self.cheapest_station = self.cheapest_stations.get(self.fuel_types[0])
        self._cache_provider = "tankerkoenig" if any(r.provider == "tankerkoenig" for r in rows) else None
        self.last_successful_update = min(
            (r.price_confirmed_at for r in rows if r.price_confirmed_at),default=self.last_update_attempt)
        self.data_stale = False
        self.retries = 0
        self.last_update_result = "ok" if self.stations else "empty"
        return self.stations
