"""Tests for the v5 runtime."""
from types import SimpleNamespace
from datetime import datetime, timezone
from mobile_fuel_stations.travel import project


def test_project_filters_market_radius_age_and_fallback():
    now = datetime.now(timezone.utc)
    row = SimpleNamespace(price_confirmed_at=now, country_code="NL", price_stale=False,
        station_stale=False, fallback_used=False,currency="EUR",price=1.5,latitude=50,
        longitude=5,name="Test",place="",street="",fuel_type="diesel")
    def check(country="NL", km=1, age=0):
        return project(row,{country},(50,5),15,now.timestamp()+age,lambda a,b: km)
    assert "latitude" not in check()
    assert not check("DE") and not check(km=16) and not check(age=604800)
    row.fallback_used=True
    assert not check()
