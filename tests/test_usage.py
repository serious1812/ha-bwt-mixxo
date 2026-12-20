"""Hardware-independent tests of actual protocol/ledger implementation."""
import importlib.util
import json
from datetime import datetime
from pathlib import Path
import unittest
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parents[1] / "custom_components" / "bwt_mixxo"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


usage = load("usage")
protocol = load("protocol")
const = load("const")
VIENNA = ZoneInfo("Europe/Vienna")


def when(text):
    return datetime.fromisoformat(text).replace(tzinfo=VIENNA)


class ProtocolTests(unittest.TestCase):
    def test_decodes_battery(self):
        self.assertEqual(protocol.decode(bytes.fromhex("7b22626174506374223a33347d00")), {"batPct": 34})

    def test_flow_pair(self):
        self.assertEqual(protocol.flow_pair({"0503": {"flow": {
            "1": {"totFlow": 101096}, "2": {"totFlow": 401096}
        }}}), (101096, 401096))

    def test_partial_and_invalid_samples(self):
        for v in (None, True, "2", -1, 1.5, float("inf"), float("nan")):
            with self.subTest(v=v):
                self.assertIsNone(protocol.flow_pair({"0503": {"flow": {
                    "1": {"totFlow": v}, "2": {"totFlow": 10}}}}))
        self.assertIsNone(protocol.flow_pair({"0503": {"flow": {"1":{"totFlow": 12}, "2":{"totFlow": 10}}}}))
        self.assertIsNone(protocol.flow_pair({}))

    def test_decode_errors(self):
        for v in (b"\xff", b"null\0", b"{", b"[]"):
            with self.subTest(v=v), self.assertRaises((ValueError, UnicodeError)):
                protocol.decode(v)


class UsageTests(unittest.TestCase):
    def setUp(self):
        self.t = when("2026-12-14T16:00:00")
        self.base = usage.UsageLedger().observe((100000, 400000), self.t)

    def test_first_sample_not_lifetime(self):
        self.assertIsNone(usage.UsageLedger().value("day", "total", self.t))
        for p in usage.PERIODS:
            for k in usage.KINDS:
                self.assertEqual(self.base.value(p, k, self.t), 0)

    def test_filtered_and_unfiltered_draw_sequence(self):
        t2 = when("2026-12-14T16:01:00")
        a = self.base.observe((101096, 401096), t2)
        b = a.observe((101096, 402050), when("2026-12-14T16:02:00"))
        for period in usage.PERIODS:
            self.assertEqual(b.value(period, "filtered", t2.replace(minute=2)), 1096)
            self.assertEqual(b.value(period, "unfiltered", t2.replace(minute=2)), 954)
            self.assertEqual(b.value(period, "total", t2.replace(minute=2)), 2050)
        self.assertEqual(self.base.value("day", "total", self.t), 0)

    def test_restart_and_duplicate(self):
        t = when("2026-12-14T16:01:00")
        a = self.base.observe((100675, 401254), t)
        restored = usage.UsageLedger(json.loads(json.dumps(a.state)))
        self.assertIs(restored.observe((100675, 401254), t), restored)
        self.assertEqual(restored.value("day", "total", t), 1254)

    def test_day_rollover(self):
        t = when("2026-12-14T23:59:00")
        a = self.base.observe((100675, 401254), t)
        t2 = when("2026-12-15T00:02:00")
        self.assertEqual(a.value("day", "total", t2), 0)
        b = a.observe((101175, 402254), t2)
        self.assertEqual(b.value("day", "total", t2), 1000)
        self.assertEqual(b.value("month", "total", t2), 2254)
        self.assertEqual(b.value("year", "total", t2), 2254)

    def test_month_and_year_rollover(self):
        t = when("2026-12-31T23:59:59")
        a = self.base.observe((100675, 401254), t)
        t2 = when("2027-01-01T00:00:01")
        b = a.observe((101175, 402454), t2)
        for period in usage.PERIODS:
            self.assertEqual(b.value(period, "total", t2), 1200)

    def test_month_only_rollover(self):
        t = when("2026-10-31T23:00:00")
        a = usage.UsageLedger().observe((100, 200), t).observe((150, 300), t)
        t2 = when("2026-11-01T01:00:00")
        b = a.observe((200, 400), t2)
        self.assertEqual(b.value("day", "total", t2), 100)
        self.assertEqual(b.value("month", "total", t2), 100)
        self.assertEqual(b.value("year", "total", t2), 200)

    def test_offline_gap_caught_at_next_observation(self):
        t = when("2026-12-16T08:00:00")
        b = self.base.observe((101000, 403000), t)
        self.assertEqual(b.value("day", "total", t), 3000)
        self.assertEqual(b.value("day", "unfiltered", t), 2000)

    def test_reset_preserves_period_sum(self):
        t = when("2026-12-14T16:01:00")
        a = self.base.observe((100675, 401254), t)
        b = a.observe((10, 20), t)
        self.assertEqual(b.state["resets"], 1)
        self.assertEqual(b.value("day", "total", t), 1254)
        c = b.observe((510, 1020), t)
        self.assertEqual(c.value("day", "total", t), 2254)

    def test_inconsistent_difference_rebaselines_without_phantom_volume(self):
        t = when("2026-12-14T16:01:00")
        a = self.base.observe((100675, 400054), t)
        self.assertEqual(a.value("day", "total", t), 0)
        self.assertEqual(a.state["resets"], 1)

    def test_bad_sample_and_backwards_clock(self):
        self.assertIs(self.base.observe(None, self.t), self.base)
        self.assertIs(self.base.observe((100, 50), self.t), self.base)
        self.assertIs(self.base.observe((100675, 401254), when("2026-12-14T15:00:00")), self.base)

    def test_invalid_store_is_not_silently_reset(self):
        for bogus in ({}, {"sample": [1,2]}, {"sample":[2,1]}):
            with self.subTest(bogus=bogus), self.assertRaises(ValueError):
                usage.UsageLedger(bogus)

    def test_dst_fall_back_uses_real_timestamps(self):
        before = when("2026-10-25T02:45:00").replace(fold=0)
        after = when("2026-10-25T02:15:00").replace(fold=1)
        a = usage.UsageLedger().observe((100, 200), before)
        b = a.observe((120, 250), after)
        self.assertEqual(b.value("day", "total", after), 50)
        self.assertEqual(usage.period_start("day", after).hour, 0)
        self.assertEqual(usage.period_start("day", after).fold, 0)

    def test_option_compatibility(self):
        class Entry:
            data = {}
            options = {}
        self.assertFalse(const.option(Entry(), "usage_enabled"))
        Entry.data = {"usage_enabled": True}
        self.assertTrue(const.option(Entry(), "usage_enabled"))
        Entry.options = {"usage_enabled": False}
        self.assertFalse(const.option(Entry(), "usage_enabled"))
        self.assertEqual(const.option(Entry(), "scan_interval"), 60)


if __name__ == "__main__":
    unittest.main()
