"""Pure decoding helpers for the observed Mixxo BLE JSON protocol."""
import json
import math


def lookup(data, path):
    for key in path:
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def decode(raw):
    """Strip the device's trailing NUL bytes and require a JSON object."""
    data = json.loads(bytes(raw).rstrip(b"\x00").decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    return data


def milliliters(value):
    """Accept only finite, non-negative integer milliliter counters."""
    if type(value) is int and value >= 0:
        return value
    if type(value) is float and math.isfinite(value) and value >= 0 and value.is_integer():
        return int(value)
    return None


def flow_pair(data):
    """Return one consistent (filtered, total) sample, both in mL."""
    filtered = milliliters(lookup(data, ("0503", "flow", "1", "totFlow")))
    total = milliliters(lookup(data, ("0503", "flow", "2", "totFlow")))
    if filtered is None or total is None or filtered > total:
        return None
    return filtered, total
