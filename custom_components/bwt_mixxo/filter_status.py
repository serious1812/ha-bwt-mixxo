"""Informational filter status derived from documented capacity warning examples.

The result is calculated by this integration; it is not the physical LED
state, a vendor status ID, or a determination of drinking-water safety.
"""
import math

from .protocol import lookup

FILTER_STATUS_OPTIONS = ("ok", "warning", "replacement_required")
VOLUME_WARNING_PERCENT = 10
FORECAST_WARNING_DAYS = 14


def _nonnegative(value):
    """Reject missing, boolean, non-numeric and non-finite device values."""
    if type(value) is int:
        return value if value >= 0 else None
    if type(value) is float and math.isfinite(value) and value >= 0:
        return value
    return None


def calculate_filter_status(data):
    """Evaluate the latest 0402 sample, never the unverified devState.

    A valid exact zero volume takes precedence. Device-reported percentages
    can be rounded, so a displayed 0% alone is not proof of zero volume.
    A known warning is useful even with an incomplete sample; return OK only
    with all three inputs valid. None means unavailable in Home Assistant.
    """
    base = ("0402", "1")
    remaining = _nonnegative(lookup(data, base + ("remCapacity",)))
    percent = _nonnegative(lookup(data, base + ("remCapacityPct",)))
    days = _nonnegative(lookup(data, base + ("remCapacityDays",)))
    if percent is not None and percent > 100:
        percent = None

    if remaining == 0:
        return "replacement_required"
    if (
        (percent is not None and percent < VOLUME_WARNING_PERCENT)
        or (days is not None and days < FORECAST_WARNING_DAYS)
    ):
        return "warning"
    if remaining is None or percent is None or days is None:
        return None
    return "ok"
