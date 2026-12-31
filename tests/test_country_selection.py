"""Independent offline checks for the country selection and v5 migration."""
import io
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "mobile_fuel_stations"
pkg = ModuleType("country_test")
pkg.__path__ = [str(ROOT)]
sys.modules["country_test"] = pkg
from country_test.country_policy import route, markets
from country_test.retired import migrate
from country_test.country_resolver import load_countries
from country_test.country_search import collect
from country_test.public_prices import french, nearby
from country_test.providers import PROVIDER_REGISTRY


class CountryTest(IsolatedAsyncioTestCase):
    def test_germany_automatic(self):
        for file in ("config_flow.py", "strings.json", "translations/en.json", "translations/de.json"):
            self.assertNotIn("enable_de", (ROOT / file).read_text())
        profile = {"provider_modes": ["tankerkoenig"], "tankerkoenig_api_key": "test"}
        self.assertEqual(route({"DE"}, profile), {"tankerkoenig"})
        self.assertEqual(route({"FR"}, profile), set())
        self.assertEqual(route({"DE"}, {"provider_modes": ["tankerkoenig"]}), set())

    def test_travel_access(self):
        for file in ("strings.json", "translations/en.json", "translations/de.json"):
            import json
            forms = json.loads((ROOT / file).read_text())
            for kind, step in (("config","user"),("options","init")):
                schema = forms[kind]["step"][step]
                for host in ("onboarding.tankerkoenig.de", "developer.petromap.eu", "mapapump.cz", "www.gov.uk"):
                    import ast
                    tree = ast.parse((ROOT / "config_flow.py").read_text())
                    links = next(ast.literal_eval(n.value) for n in tree.body
                                 if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "PROVIDER_LINKS")
                    self.assertIn(host, schema["description"].format(**links))
                self.assertIn("petromap_api_key",schema["data"])
        profile = {"provider_modes":["tankerkoenig","petromap"],
                   "tankerkoenig_api_key":"de", "petromap_api_key":"at"}
        self.assertEqual(route({"DE","AT"},profile), {"tankerkoenig"})
        profile["petromap_privacy_accepted"] = True
        self.assertEqual(route({"AT"},profile), {"petromap"})
        self.assertEqual(route({"DE"},profile), {"tankerkoenig"})
        self.assertEqual(route({"DE","AT"},profile), {"tankerkoenig","petromap"})
        self.assertFalse(route({"FR","ES"},profile))

    def test_travel_scope(self):
        from country_test.travel import gaps
        owner = SimpleNamespace(countries={"DE","FR","NL"})
        row = SimpleNamespace(country_code="FR", fuel_type="diesel", price=1.6,
                              price_stale=False, is_open=True)
        self.assertEqual(gaps(owner,[row],"diesel"),{"NL"})
        self.assertEqual(gaps(owner,[],"diesel"),{"FR","NL"})
        self.assertEqual(gaps(owner,[row],"e10"),{"FR","NL"})

    def test_mixed_entry(self):
        old = {"provider_mode":"auto","provider_modes":["tankerkoenig","nakordoni"],
               "nakordoni_auth_method":"oauth2","token":{"access_token":"retired"},
               "auth_implementation":"nakordoni","tankerkoenig_api_key":"keep",
               "petromap_api_key":"inactive","petromap_privacy_accepted":True}
        data,opts = migrate(old,{"nakordoni_api_key":"keep","radius":15})
        self.assertNotIn("retired",str((data,opts)))
        self.assertNotIn("nakordoni",data["provider_modes"])
        self.assertEqual(opts,{"nakordoni_api_key":"keep","radius":15})
        self.assertEqual(data["petromap_api_key"],"inactive")
        self.assertFalse(route({"AT"},data))
        self.assertEqual(route({"DE","FR"},data),{"tankerkoenig"})
        self.assertEqual(migrate(data,opts),(data,opts))

    def test_only_retired(self):
        data,opts = migrate({"provider_mode":"nakordoni","api_key":"retired",
                   "nakordoni_privacy_accepted":True},{"token":{"access_token":"retired"}})
        self.assertNotIn("retired",str((data,opts)))
        self.assertFalse(route({"DE","AT"},data))

    def test_borders(self):
        for point, expected in [((49.23,7),{"DE","FR"}),((49.47,6.37),{"LU","DE","FR"}),
                      ((50.77,6.08),{"DE","NL","BE"}),((48.85,2.35),{"FR"}),
                      ((52.37,4.90),{"NL"}),((41.38,2.17),{"ES"}),((53.55,9.99),{"DE"})]:
            self.assertEqual(markets(load_countries(),point,15),expected)

    async def test_country_calls(self):
        owner=SimpleNamespace(fuel_types=["diesel"],options={"provider_modes":["tankerkoenig"],
                             "tankerkoenig_api_key":"test"},countries={"DE","FR"},sources={})
        with patch("country_test.country_search.existing_rows",return_value=[]), patch(
                "country_test.country_search.search_local",AsyncMock(return_value=[])) as local, patch(
                "country_test.public_prices.national",AsyncMock(return_value=[])) as national:
            await collect(owner,(49.23,7),15)
            self.assertEqual(local.await_args.args[1],"tankerkoenig")
            self.assertEqual(national.await_args.args[1],"FR")
            owner.countries={"NL"}
            await collect(owner,(52.37,4.9),15)
            self.assertEqual(local.await_count,1)
            self.assertEqual(national.await_count,1)

    def test_prices(self):
        buf=io.BytesIO()
        stamp=datetime.now(timezone.utc)
        with zipfile.ZipFile(buf,"w") as archive:
            archive.writestr("a.xml",f'<pdv_liste><pdv id="a" latitude="4919000" longitude="690000"><prix nom="Gazole" maj="{stamp.isoformat()}" valeur="1.7"/></pdv></pdv_liste>')
        rows=list(french(buf.getvalue()))
        self.assertEqual(len(nearby(rows,"FR",(49.2,6.9),15,["diesel"],stamp.timestamp())),1)
        self.assertFalse(nearby(rows,"FR",(49.2,6.9),15,["e10"],stamp.timestamp()))
        self.assertFalse(nearby(rows,"FR",(49.2,6.9),15,["diesel"],stamp.timestamp()+300000))

    async def test_no_travel_without_consent(self):
        from country_test.travel import refresh
        owner = SimpleNamespace(options={"nakordoni_api_key":"test"})
        await refresh(owner,[],(50,5),15,None)
        self.assertFalse(owner.travel)

    def test_free_coverage_per_grade_and_country(self):
        from country_test.travel import missing_grades
        owner = SimpleNamespace(countries={"DE","FR","DK","NL"}, options={"sort_fuel":"e10"},
            fuel_types=["e10","e5"], free_display={("DK","e10")})
        row = SimpleNamespace(country_code="FR", fuel_type="e10", price=1.6,
                              price_stale=False, is_open=True)
        self.assertEqual(missing_grades(owner,[row]), {"e10":{"NL"},"e5":{"FR","DK","NL"}})
        row.is_open = False
        self.assertIn("FR",missing_grades(owner,[row])["e10"])
        row.is_open = True
        row.price_stale = True
        self.assertIn("FR",missing_grades(owner,[row])["e10"])
        owner.countries = {"DE"}
        self.assertFalse(missing_grades(owner,[row]))

    async def test_uncovered_market_with_two_fuels(self):
        from country_test.travel import refresh
        from country_test.const import DOMAIN
        owner = SimpleNamespace(countries={"NL"}, options={"nakordoni_api_key":"test",
            "nakordoni_privacy_accepted":True,"sort_fuel":"e10","station_count":5},
            fuel_types=["e5","e10"], session=None, stopped=False, sources={},
            hass=SimpleNamespace(data={DOMAIN:{}}))
        with patch("country_test.travel.NakordoniProvider") as factory, patch(
                "country_test.travel.asyncio.sleep", AsyncMock()):
            client = factory.return_value
            client.last_response_metadata = None
            client.async_get_account_usage = AsyncMock(return_value=SimpleNamespace(
                markets_approved=("NL",),fuel=SimpleNamespace(remaining=10)))
            client.async_search = AsyncMock(return_value=[])
            await refresh(owner,[],(52,5),15,None)
            self.assertEqual([call.args[0].fuel_type for call in client.async_search.await_args_list],
                             ["e10","e5"])
            await refresh(owner,[],(52,5),15,None)
            self.assertEqual(client.async_search.await_count,2)
