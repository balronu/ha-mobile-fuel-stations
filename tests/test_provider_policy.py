"""Tests for the v5 runtime."""
from mobile_fuel_stations.country_policy import route


def test_no_cross_border_credentials():
    keys = dict(provider_modes=["tankerkoenig","petromap"],
                tankerkoenig_api_key="test",petromap_api_key="test")
    assert route({"AT"},keys) == set()
    keys["petromap_privacy_accepted"] = True
    assert route({"PL"},keys) == set()
    assert route({"AT","DE"},keys) == {"petromap","tankerkoenig"}
    keys["provider_modes"] = []
    assert not route({"AT","DE"},keys)
