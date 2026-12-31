import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import aiohttp
import pytest

import mobile_fuel_stations.config_flow as config_flow_module
from mobile_fuel_stations.config_flow import MobileFuelStationsConfigFlow, _schema
from mobile_fuel_stations.const import (
    CONF_API_KEY,
    CONF_PETROMAP_API_KEY,
    CONF_COOLDOWN,
    CONF_FUEL_TYPE,
    CONF_LOCATION_ENTITY,
    CONF_MOVEMENT_THRESHOLD,
    CONF_MOVEMENT_UPDATES,
    CONF_PROVIDER_MODE,
    CONF_RADIUS,
    CONF_STATION_COUNT,
    CONF_TANKERKOENIG_API_KEY,
    CONF_UPDATE_INTERVAL,
    PROVIDER_AUTO,
    PROVIDER_PETROMAP,
    PROVIDER_TANKERKOENIG,
)
from mobile_fuel_stations.providers.base import (
    ProviderAuthError,
    ProviderDailyBudgetError,
    ProviderInsufficientCreditsError,
    ProviderNetworkError,
    ProviderPermissionError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    ProviderCapabilities,
)
from mobile_fuel_stations.providers import PROVIDER_REGISTRY, ProviderRegistration
from mobile_fuel_stations.providers.petromap import (
    async_validate_petromap_credentials,
)


class _FakeResponse:
    def __init__(self, status, payload=None):
        self.status = status
        self.payload = payload

    async def json(self, *, content_type=None):
        del content_type
        return self.payload


class _FakeRequest:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error

    async def __aenter__(self):
        if self.error:
            raise self.error
        return self.response

    async def __aexit__(self, exc_type, exc, traceback):
        return False


class _FakeSession:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return _FakeRequest(self.response, self.error)


def test_usage_validator_is_one_request_and_has_no_places_data():
    session = _FakeSession(_FakeResponse(200))

    asyncio.run(async_validate_petromap_credentials(session, "TEST_SECRET_DO_NOT_LEAK"))

    assert len(session.calls) == 1
    url, kwargs = session.calls[0]
    assert url == "https://api.petromap.eu/v2/usage"
    assert kwargs["headers"] == {"x-api-key": "TEST_SECRET_DO_NOT_LEAK"}
    assert "params" not in kwargs
    assert "places" not in url


@pytest.mark.parametrize(
    ("status", "code", "exception"),
    [
        (401, "INVALID_CREDENTIAL", ProviderAuthError),
        (403, "SCOPE_NOT_PERMITTED", ProviderPermissionError),
        (429, "RATE_LIMITED", ProviderRateLimitError),
        (429, "DAILY_BUDGET_EXHAUSTED", ProviderDailyBudgetError),
        (429, "INSUFFICIENT_CREDITS", ProviderInsufficientCreditsError),
        (503, "ROUTING_UNAVAILABLE", ProviderUnavailableError),
    ],
)
def test_usage_validator_maps_documented_errors_without_retry(status, code, exception):
    session = _FakeSession(_FakeResponse(status, {"error": code}))

    with pytest.raises(exception):
        asyncio.run(async_validate_petromap_credentials(session, "dummy"))
    assert len(session.calls) == 1


def test_usage_validator_maps_timeout_and_connection_errors_without_retry():
    timeout_session = _FakeSession(error=asyncio.TimeoutError())
    with pytest.raises(ProviderTimeoutError):
        asyncio.run(async_validate_petromap_credentials(timeout_session, "dummy"))
    assert len(timeout_session.calls) == 1

    connection_session = _FakeSession(error=aiohttp.ClientConnectionError())
    with pytest.raises(ProviderNetworkError):
        asyncio.run(async_validate_petromap_credentials(connection_session, "dummy"))
    assert len(connection_session.calls) == 1


@pytest.mark.parametrize("consent", [True,False])
@pytest.mark.parametrize("key", ["sample",""])
@pytest.mark.parametrize("existing", ["old",""])
def test_profile_uses_separate_keys_and_requires_consent(consent,key,existing):
    from mobile_fuel_stations.config_flow import settings, form
    from mobile_fuel_stations.country_policy import route
    current = {"petromap_api_key":existing}
    schema = form(current).schema
    assert "petromap_api_key" in schema and "petromap_privacy_accepted" in schema
    assert "api_key" not in schema
    result = settings(current, {"fuel_type":"diesel", "petromap_api_key":key,
                               "petromap_privacy_accepted":consent,"tankerkoenig_api_key":"de"})
    merged = current | result
    assert merged["petromap_api_key"] == (key or existing)
    assert route({"DE"}, merged) == {"tankerkoenig"}
    assert route({"AT"}, merged) == ({"petromap"} if consent and (key or existing) else set())
