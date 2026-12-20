"""Offline filter-status boundary tests; no connection/write to the device."""
import importlib
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).parents[1] / "custom_components" / "bwt_mixxo"
package = types.ModuleType("_pure_mixxo_filter")
package.__path__ = [str(ROOT)]
with patch.dict(sys.modules, {package.__name__: package}):
    status = importlib.import_module(f"{package.__name__}.filter_status")


def sample(volume=1000000, percent=50, days=100, code=2000):
    return {
        "0402": {"1": {
            "remCapacity": volume,
            "remCapacityPct": percent,
            "remCapacityDays": days,
        }},
        "0201": {"devState": code, "activeStates": [code]},
    }


class FilterStatusTests(unittest.TestCase):
    def assert_status(self, expected, **kwargs):
        self.assertEqual(status.calculate_filter_status(sample(**kwargs)), expected)

    def test_normal_sample(self):
        self.assert_status("ok", volume=2114428, percent=70, days=333)

    def test_exact_warning_boundaries(self):
        self.assert_status("ok", percent=10, days=14)
        self.assert_status("warning", percent=9.999, days=14)
        self.assert_status("warning", percent=10, days=13.999)

    def test_percent_only_warning(self):
        self.assert_status("warning", percent=9, days=200)

    def test_forecast_only_warning(self):
        self.assert_status("warning", percent=80, days=13)

    def test_zero_volume_has_priority(self):
        self.assert_status("replacement_required", volume=0, percent=0, days=0)
        self.assert_status("replacement_required", volume=0.0, percent=90, days=100)

    def test_rounded_zero_percent_is_not_empty(self):
        self.assert_status("warning", volume=1, percent=0, days=10)

    def test_zero_forecast_is_not_empty(self):
        self.assert_status("warning", volume=100, percent=1, days=0)

    def test_partial_samples_do_not_claim_healthy(self):
        for field in ("volume", "percent", "days"):
            with self.subTest(field=field):
                self.assert_status(None, **{field: None})

    def test_known_warning_can_survive_missing_data(self):
        self.assert_status("warning", percent=9, days=None, volume=None)
        self.assert_status("warning", percent=None, days=13, volume=None)
        self.assert_status("replacement_required", volume=0, percent=None, days=None)

    def test_invalid_nonfinite_and_boolean_values(self):
        for field in ("volume", "percent", "days"):
            for value in (True, False, -1, "0", float("nan"), float("inf"), float("-inf"), [], {}):
                with self.subTest(field=field, value=value):
                    self.assert_status(None, **{field: value})
        self.assert_status(None, percent=101)

    def test_missing_characteristic_and_no_previous_values(self):
        for data in ({}, None, {"0402": None}, {"0402":{"1":[]}}):
            with self.subTest(data=data):
                self.assertIsNone(status.calculate_filter_status(data))

    def test_independent_of_unverified_bwt_codes(self):
        for code in (2000, 2001, 2002, 7001, 8001, None):
            with self.subTest(code=code):
                self.assert_status("ok", code=code)
                self.assert_status("warning", percent=5, code=code)

    def test_only_documented_options_returned(self):
        self.assertEqual(set(status.FILTER_STATUS_OPTIONS), {
            "ok", "warning", "replacement_required"})


if __name__ == "__main__":
    unittest.main()
