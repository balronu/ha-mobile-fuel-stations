from types import SimpleNamespace
from datetime import datetime, timezone, timedelta
import pytest
from mobile_fuel_stations.travel import project


@pytest.mark.parametrize("age,valid", [(None,False),(-1,False),(0,True),(604799,True),(604800,False),(700000,False)])
@pytest.mark.parametrize("field",["price_confirmed_at","price_updated_at"])
def test_display_expiry(age,valid,field):
    now = datetime.now(timezone.utc)
    row=SimpleNamespace(price_confirmed_at=None,price_updated_at=None,price_stale=False,
        country_code="NL",station_stale=False,fallback_used=False,currency="EUR",
        price=1.5,latitude=50,longitude=5,name="Test",place="",street="",fuel_type="diesel")
    if age is not None:
        setattr(row,field,now-timedelta(seconds=age))
    assert bool(project(row,{"NL"},(50,5),15,now.timestamp(),lambda a,b: 0)) == valid
