"""No HA installation required."""
import asyncio
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import IsolatedAsyncioTestCase

spec = spec_from_file_location("pool", Path(__file__).parents[1] / "custom_components/mobile_fuel_stations/europe_pool.py")
pool = module_from_spec(spec)
spec.loader.exec_module(pool)


class Fake:
    def __init__(self, session, executor, options, enabled, clock):
        self.session, self.executor, self.options = session, executor, options
        self.clock, self.enabled, self.cache = clock, enabled, {}
        self.lock = asyncio.Lock()

    async def fetch(self, pid, **kwargs):
        async with self.lock:
            if pid not in self.cache:
                await asyncio.sleep(0)
                self.session.append(pid)
                self.cache[pid] = NS(rows=(), headers={})
            return self.cache[pid]

    async def rates(self, need_uah):
        return {}


class PoolTest(IsolatedAsyncioTestCase):
    def setUp(self):
        self.hass = NS(data={})
        self.calls = []
        self.providers = {p: NS(storage="live" if p=="live" else "open",
                                key="token" if p=="secret" else None)
                          for p in ("public", "live", "secret", "ro_am")}

    def client(self, enabled=None):
        feeds = Fake(self.calls, None, {"token": "test"}, self.providers if enabled is None else enabled, None)
        pool.attach(self.hass, feeds, self.providers)
        return feeds

    async def test_parallel(self):
        a,b = self.client(), self.client()
        x,y = await asyncio.gather(a.fetch("public"), b.fetch("public"))
        self.assertEqual(self.calls, ["public"])
        self.assertIsNot(x,y)
        self.assertIsNot(x.headers,y.headers)
        self.assertEqual(a.shared.options, {})

    async def test_private(self):
        for pid in ("secret","live","ro_am"):
            await self.client().fetch(pid)
            self.assertNotIn(pid, self.hass.data[pool.POOL].cache)

    async def test_disabled_location_or_variant(self):
        await self.client([]).fetch("public")
        await self.client().fetch("public", point=(1,2))
        await self.client().fetch("public", variant="other")
        self.assertFalse(self.hass.data[pool.POOL].cache)
