"""Version 5 contract. Earlier contracts are retained in the 0.8.x history."""
from mobile_fuel_stations.config_flow import settings, form, PROVIDER_LINKS
from mobile_fuel_stations.const import CONFIG_ENTRY_VERSION


def test_setup_options_credential_retention():
    assert CONFIG_ENTRY_VERSION == 5
    current = {"tankerkoenig_api_key":"sample","provider_modes":["tankerkoenig"]}
    for key in ("tankerkoenig_api_key", "nakordoni_api_key","petromap_api_key"):
        assert key in form(current).schema
    assert all(url.startswith("https://") for url in PROVIDER_LINKS.values())
    values = {"fuel_type":"diesel", "tankerkoenig_api_key":""}
    changed = settings(current,values)
    assert changed["provider_modes"] == ["tankerkoenig"]
    assert "tankerkoenig_api_key" not in changed
    current["provider_modes"] = []
    assert not settings(current,values)["provider_modes"]
    assert settings(current,dict(values,tankerkoenig_api_key="new"))["provider_modes"] == ["tankerkoenig"]
    assert not settings({},dict(values,nakordoni_privacy_accepted=True))["nakordoni_privacy_accepted"]
