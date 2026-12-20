from datetime import datetime
import math
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.util import dt as dt_util
from homeassistant.helpers.event import async_track_time_change
from homeassistant.core import callback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from .filter_status import FILTER_STATUS_OPTIONS, calculate_filter_status
from .protocol import flow_pair, lookup
from .usage import KINDS, PERIODS, period_start

# key, name, path, unit, divisor, device class, state class
SENSORS = [
("battery", "Battery", ("0403","batPct"), "%", 1, "battery", "measurement"),
("voltage", "Battery voltage", ("0403","batV"), "V", 1000, "voltage", "measurement"),
("capacity", "Filter capacity", ("0401","1","totCap"), "L", 1000, None, None),
("remaining", "Filter remaining", ("0402","1","remCapacity"), "L", 1000, None, None),
("remaining_pct", "Filter remaining percent", ("0402","1","remCapacityPct"), "%", 1, None, "measurement"),
("days", "Filter remaining days", ("0402","1","remCapacityDays"), "d", 1, None, None),
("expiry", "Filter expiry", ("0401","1","expDate"), None, None, "date", None),
("flow1", "Filtered water", ("0503","flow","1","totFlow"), "L", 1000, "water", "total_increasing"),
("flow2", "Total water", ("0503","flow","2","totFlow"), "L", 1000, "water", "total_increasing"),
("rssi", "WiFi signal", ("0104","rssi"), "dBm", 1, "signal_strength", "measurement"),
("firmware", "Firmware", ("0201","fwRev"), None, None, None, None),
("remote_firmware", "Remote firmware", ("0201","remoteFirmwareRunning"), None, None, None, None),
("hardware", "Hardware", ("0201","hwRev"), None, None, None, None),
("status", "Device status code", ("0201","devState"), None, None, None, None),
("unfiltered", "Unfiltered water", (), "L", 1000, "water", "total_increasing"),
("filtered_share", "Filtered water share", (), "%", 1, None, None),
("ble_rssi", "Bluetooth signal", ("ble_rssi",), "dBm", 1, "signal_strength", "measurement"),
("last_success", "Last successful read", ("last_success",), None, None, "timestamp", None),
("product_code", "Product code", ("0201","productCode"), None, None, None, None),
]

SENSORS += [
("expiry_days", "Days until expiry", ("0401","1","expDate"), "d", None, None, None),
("active_states", "Active states", ("0201","activeStates"), None, None, None, None),
("read_errors", "Read errors", ("read_errors",), None, None, None, None),
]

ICONS = {"capacity":"mdi:water-filter", "remaining":"mdi:water-filter", "remaining_pct":"mdi:percent", "days":"mdi:calendar-clock", "expiry":"mdi:calendar-end", "flow1":"mdi:water-check", "flow2":"mdi:water", "unfiltered":"mdi:water-outline", "filtered_share":"mdi:percent", "firmware":"mdi:chip", "remote_firmware":"mdi:chip", "hardware":"mdi:chip", "status":"mdi:information-outline", "product_code":"mdi:barcode", "ble_rssi":"mdi:bluetooth", "last_success":"mdi:clock-check-outline"}

def device_info(coordinator):
    return {
        "identifiers": {(DOMAIN, coordinator.address)},
        "name": "BWT Mixxo",
        "manufacturer": "BWT",
        "model": "Mixxo",
        "sw_version": lookup(coordinator.data, ("0201", "fwRev")),
        "hw_version": lookup(coordinator.data, ("0201", "hwRev")),
    }


class MixxoSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    def __init__(self, coordinator, spec):
        super().__init__(coordinator)
        key, name, self.path, unit, self.divisor, dc, sc = spec
        self._attr_unique_id = f"{coordinator.address}_{key}"
        self.key = key
        self._attr_icon = ICONS.get(key)
        if key in {"firmware", "remote_firmware", "hardware", "status", "rssi", "ble_rssi", "last_success", "product_code", "active_states", "read_errors"}:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if key == "voltage":
            self._attr_suggested_display_precision = 3
        elif unit == "L":
            self._attr_suggested_display_precision = 1
        self._attr_translation_key = key
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dc
        self._attr_state_class = sc
        self._attr_device_info = device_info(coordinator)
    @property
    def native_value(self):
        if self.key in {"flow1", "flow2", "unfiltered", "filtered_share"}:
            pair = flow_pair(self.coordinator.data)
            if pair is None:
                return None
            a, b = pair
            if self.key == "flow1":
                return a / 1000
            if self.key == "flow2":
                return b / 1000
            return (b-a)/1000 if self.key == "unfiltered" else round(100*a/b, 2) if b else None
        value = lookup(self.coordinator.data, self.path)
        if self.key == "active_states":
            return ", ".join(map(str, value))[:255] if isinstance(value, list) and value else "[]" if value == [] else None
        if self.key in {"expiry", "expiry_days"}:
            try:
                date = datetime.strptime(value, "%d.%m.%Y").date()
                return (date - dt_util.now().date()).days if self.key == "expiry_days" else date
            except (ValueError, TypeError):
                return None
        if self.divisor:
            if type(value) not in (int, float) or not math.isfinite(value):
                return None
            return value / self.divisor if self.divisor != 1 else value
        return value if isinstance(value, (str, int, float, datetime)) else None

    @property
    def extra_state_attributes(self):
        if self.key == "read_errors":
            return {"failed_characteristics": self.coordinator.data.get("failed_reads", [])}
        return None
    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        if self.key == "expiry_days":
            self.async_on_remove(async_track_time_change(self.hass, self._midnight, hour=0, minute=0, second=0))
    @callback
    def _midnight(self, now):
        self.async_write_ha_state()
    @property
    def available(self):
        return super().available and self.native_value is not None

class MixxoFilterStatusSensor(CoordinatorEntity, SensorEntity):
    """Calculated filter maintenance status; independent of raw BWT codes."""

    _attr_has_entity_name = True
    _attr_translation_key = "filter_status"
    _attr_device_class = "enum"
    _attr_options = list(FILTER_STATUS_OPTIONS)
    _attr_icon = "mdi:water-filter"

    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address}_filter_status"
        self._attr_device_info = device_info(coordinator)

    @property
    def native_value(self):
        return calculate_filter_status(self.coordinator.data)

    @property
    def available(self):
        return super().available and self.native_value is not None


class MixxoUsageSensor(CoordinatorEntity, SensorEntity):
    """Calendar consumption, reset independently of lifetime totals."""
    _attr_has_entity_name = True
    _attr_device_class = "water"
    _attr_state_class = "total"
    _attr_native_unit_of_measurement = "L"
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator, kind, period):
        super().__init__(coordinator)
        self.kind, self.period = kind, period
        key = f"usage_{kind}_{period}"
        self._attr_unique_id = f"{coordinator.address}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = device_info(coordinator)
        self._attr_icon = {
            "filtered": "mdi:water-check",
            "unfiltered": "mdi:water-outline",
            "total": "mdi:water",
        }[kind]

    @property
    def last_reset(self):
        return dt_util.as_utc(period_start(self.period, dt_util.now()))

    @property
    def native_value(self):
        value = self.coordinator.ledger.value(self.period, self.kind, dt_util.now())
        return value / 1000 if value is not None else None

    @property
    def available(self):
        return super().available and self.coordinator.usage_ok and self.native_value is not None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_track_time_change(
            self.hass, self._midnight, hour=0, minute=0, second=0
        ))

    @callback
    def _midnight(self, now):
        self.async_write_ha_state()


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [MixxoSensor(coordinator, spec) for spec in SENSORS]
    entities.append(MixxoFilterStatusSensor(coordinator))
    if coordinator.usage_enabled:
        entities.extend(
            MixxoUsageSensor(coordinator, kind, period)
            for kind in KINDS for period in PERIODS
        )
    async_add_entities(entities)
