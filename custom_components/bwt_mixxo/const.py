"""Constants and compatible option defaults."""
DOMAIN = "bwt_mixxo"
UUID = "7d3f{}-bdde-467c-ac57-8efd2ae9c3b5"
READ_KEYS = ("0403", "0402", "0401", "0503", "0201", "0202", "0104", "0204")
PLATFORMS = ["sensor", "binary_sensor"]

DEFAULTS = {
    "scan_interval": 60,
    "battery_threshold": 20,
    "filter_threshold": 10,
    "expiry_threshold": 30,
    "usage_enabled": False,
}


def option(entry, key):
    """Existing entries have no usage_enabled flag; new entries opt in."""
    return entry.options.get(key, entry.data.get(key, DEFAULTS[key]))
