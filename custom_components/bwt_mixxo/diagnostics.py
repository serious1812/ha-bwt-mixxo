"""Explicit, privacy-minimizing diagnostics; no raw BLE payloads."""
import re

from .const import DOMAIN, READ_KEYS, option
from .protocol import lookup


def _version(value):
    return value if isinstance(value, str) and re.fullmatch(r"[0-9][0-9A-Za-z.+_-]{0,31}", value) else None


def _code(value):
    return value if type(value) is int else None


def _codes(value):
    return [v for v in value if type(v) is int][:64] if isinstance(value, list) else None


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data or {}
    # Do not export entry data, device address, product code, IoT ID,
    # WLAN details, timestamps, lifetime consumption or stored usage.
    return {
        "options": {
            key: option(entry, key)
            for key in ("scan_interval", "battery_threshold", "filter_threshold",
                        "expiry_threshold", "usage_enabled")
        },
        "connection": {
            "last_update_success": coordinator.last_update_success,
            "readable_characteristics": [key for key in READ_KEYS if key in data],
            "failed_characteristics": data.get("failed_reads", []),
            "bluetooth_rssi": data.get("ble_rssi"),
        },
        "device": {
            "firmware": _version(lookup(data, ("0201", "fwRev"))),
            "hardware": _version(lookup(data, ("0201", "hwRev"))),
            "remote_firmware": _version(lookup(data, ("0201", "remoteFirmwareRunning"))),
            "raw_status": _code(lookup(data, ("0201", "devState"))),
            "raw_active_states": _codes(lookup(data, ("0201", "activeStates"))),
        },
        "usage": {
            "baseline_initialized": coordinator.ledger.state is not None,
            "available": coordinator.last_update_success and coordinator.usage_ok,
            "counter_discontinuities": (
                coordinator.ledger.state["resets"] if coordinator.ledger.state else None
            ),
        },
    }
