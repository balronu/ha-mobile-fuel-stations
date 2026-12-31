"""Version 5 contract. Earlier contracts are retained in the 0.8.x history."""
from mobile_fuel_stations.retired import migrate


def test_remove_legacy_grants_and_require_new_consent():
    for key in ("auth_implementation","oauth_token","token","nakordoni_refresh_token",
                "nakordoni_privacy_accepted"):
        data, options = migrate({key:"secret"}, {key:"secret"})
        assert key not in data and key not in options
