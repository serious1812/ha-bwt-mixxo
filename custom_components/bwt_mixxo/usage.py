"""Persistent calendar counters, based solely on complete lifetime samples.

All arithmetic uses integer mL. A delta belongs to the local calendar
period in which it was observed, not an inferred time of consumption.
"""
from datetime import datetime
import math

PERIODS = ("day", "month", "year")
KINDS = ("filtered", "unfiltered", "total")


def period_keys(now):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Timezone-aware timestamp required")
    return dict(zip(PERIODS, (now.date().isoformat(), now.strftime("%Y-%m"), str(now.year)), strict=True))


def period_start(period, now):
    """Start of the calendar bucket in Home Assistant's local timezone."""
    keys = {"hour": 0, "minute": 0, "second": 0, "microsecond": 0, "fold": 0}
    if period in ("month", "year"):
        keys["day"] = 1
    if period == "year":
        keys["month"] = 1
    return now.replace(**keys)


def _valid_pair(pair):
    return (
        isinstance(pair, (tuple, list)) and len(pair) == 2
        and all(type(n) is int and n >= 0 for n in pair)
        and pair[0] <= pair[1]
    )


class UsageLedger:
    """Immutable-by-convention state; each update returns a new candidate."""

    def __init__(self, state=None):
        if state is not None:
            if not isinstance(state, dict) or not _valid_pair(state.get("sample")):
                raise ValueError("Invalid stored sample")
            timestamp = state.get("timestamp")
            if type(timestamp) not in (int, float) or not math.isfinite(timestamp):
                raise ValueError("Invalid stored timestamp")
            buckets = state.get("buckets")
            if not isinstance(buckets, dict) or set(buckets) != set(PERIODS):
                raise ValueError("Invalid stored buckets")
            for period, bucket in buckets.items():
                if not isinstance(bucket, dict) or not _valid_pair(bucket.get("counts")):
                    raise ValueError("Invalid stored counters")
                fmt = {"day": "%Y-%m-%d", "month": "%Y-%m", "year": "%Y"}[period]
                if not isinstance(bucket.get("key"), str):
                    raise ValueError("Invalid stored period")
                datetime.strptime(bucket["key"], fmt)
            if type(state.get("resets")) is not int or state["resets"] < 0:
                raise ValueError("Invalid reset count")
        self.state = state

    def observe(self, sample, now):
        """Return a candidate state, or self for missing/stale/invalid samples."""
        if not _valid_pair(sample):
            return self
        keys = period_keys(now)
        previous = self.state
        if previous is not None and now.timestamp() < previous["timestamp"]:
            return self
        delta_f = delta_t = 0
        resets = previous["resets"] if previous else 0
        if previous:
            prev_f, prev_t = previous["sample"]
            delta_f, delta_t = sample[0] - prev_f, sample[1] - prev_t
            if delta_f < 0 or delta_t < 0 or sample[1] - sample[0] < prev_t - prev_f:
                # A non-monotonic lifetime counter: re-baseline without adding
                # guessed usage, but preserve previously accumulated amounts.
                delta_f = delta_t = 0
                resets += 1
        buckets = {}
        for period, key in keys.items():
            old = previous["buckets"][period] if previous else None
            f, t = old["counts"] if old and old["key"] == key else (0, 0)
            buckets[period] = {"key": key, "counts": [f + delta_f, t + delta_t]}
        if previous and list(sample) == previous["sample"] and buckets == previous["buckets"]:
            return self
        return UsageLedger({
            "sample": list(sample), "timestamp": now.timestamp(),
            "buckets": buckets, "resets": resets,
        })

    def value(self, period, kind, now):
        """Return current period mL, or None before any baseline exists."""
        if self.state is None:
            return None
        bucket = self.state["buckets"][period]
        if now.timestamp() < self.state["timestamp"]:
            return None
        f, t = bucket["counts"] if bucket["key"] == period_keys(now)[period] else (0, 0)
        return {"filtered": f, "unfiltered": t-f, "total": t}[kind]
