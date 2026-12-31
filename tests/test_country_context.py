"""Tests for the v5 runtime."""
from mobile_fuel_stations.country_policy import markets
from mobile_fuel_stations.country_resolver import load_countries


def test_cross_border_search_moves_with_vehicle():
    data = load_countries()
    for point, expected in [((53.55,9.99),{"DE"}),((49.23,7),{"DE","FR"}),((48.85,2.35),{"FR"})]:
        assert markets(data, point, 15) == expected
