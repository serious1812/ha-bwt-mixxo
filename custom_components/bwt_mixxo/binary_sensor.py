"""Read-only device state and configurable informational warnings."""
from datetime import datetime
import math

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN, option
from .protocol import lookup
from .sensor import device_info


class Stagnation(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_icon = "mdi:water-alert"
    _attr_translation_key = "stagnation"

    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address}_stagnation"
        self._attr_device_info = device_info(coordinator)

    @property
    def is_on(self):
        value = lookup(self.coordinator.data, ("0202", "waterStagnation"))
        return value if type(value) is bool else None

    @property
    def available(self):
        return super().available and self.is_on is not None


class MixxoWarning(Stagnation):
    _attr_device_class = "problem"

    def __init__(self, coordinator, key, path, threshold):
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address}_{key}"
        self._attr_translation_key = key
        self._attr_icon = None
        self.key, self.path, self.threshold = key, path, threshold

    @property
    def is_on(self):
        value = lookup(self.coordinator.data, self.path)
        if self.key == "expiry_warning":
            try:
                value = (datetime.strptime(value, "%d.%m.%Y").date() - dt_util.now().date()).days
            except (TypeError, ValueError):
                return None
        return value <= self.threshold if type(value) in (float, int) and math.isfinite(value) else None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        if self.key == "expiry_warning":
            self.async_on_remove(async_track_time_change(
                self.hass, self._midnight, hour=0, minute=0, second=0
            ))

    @callback
    def _midnight(self, now):
        self.async_write_ha_state()


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        Stagnation(coordinator),
        MixxoWarning(coordinator, "battery_warning", ("0403", "batPct"), option(entry, "battery_threshold")),
        MixxoWarning(coordinator, "filter_warning", ("0402", "1", "remCapacityPct"), option(entry, "filter_threshold")),
        MixxoWarning(coordinator, "expiry_warning", ("0401", "1", "expDate"), option(entry, "expiry_threshold")),
    ])
