"""Read-only local BWT Mixxo integration."""
import asyncio
from datetime import timedelta
import logging

from bleak import BleakClient
from bleak_retry_connector import establish_connection
from homeassistant.components import bluetooth
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import DOMAIN, PLATFORMS, READ_KEYS, UUID, option
from .protocol import decode, flow_pair
from .usage import UsageLedger

_LOGGER = logging.getLogger(__name__)


def usage_store(hass, entry):
    return Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.usage")


class MixxoCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(
            hass, _LOGGER, name=DOMAIN, config_entry=entry,
            update_interval=timedelta(seconds=option(entry, "scan_interval")),
        )
        self.address = entry.data["address"]
        self.usage_enabled = option(entry, "usage_enabled")
        self.ledger = UsageLedger()
        self.store = usage_store(hass, entry)
        self.usage_loaded = False
        self.usage_ok = False

    async def _update_usage(self, data):
        """Commit storage before publishing the new counter values."""
        self.usage_ok = False
        if not self.usage_enabled:
            return
        try:
            if not self.usage_loaded:
                self.ledger = UsageLedger(await self.store.async_load())
                self.usage_loaded = True
            pair = flow_pair(data)
            if pair is None:
                return
            candidate = self.ledger.observe(pair, dt_util.now())
            if candidate is not self.ledger:
                await self.store.async_save(candidate.state)
                self.ledger = candidate
            self.usage_ok = True
        except Exception as err:
            # Do not publish uncommitted values or silently overwrite invalid state.
            _LOGGER.warning("Mixxo usage storage/update failed (%s)", type(err).__name__)

    async def _async_update_data(self):
        device = bluetooth.async_ble_device_from_address(self.hass, self.address, connectable=True)
        if device is None:
            raise UpdateFailed("No connectable Bluetooth proxy sees Mixxo")
        client = None
        data = {}
        failed = []
        try:
            async with asyncio.timeout(45):
                client = await establish_connection(BleakClient, device, "BWT Mixxo")
                for key in READ_KEYS:
                    try:
                        raw = await client.read_gatt_char(UUID.format(key))
                        data[key] = decode(raw)
                    except Exception as err:
                        failed.append(key)
                        _LOGGER.debug("Read %s failed (%s)", key, type(err).__name__)
        except Exception as err:
            raise UpdateFailed(f"Bluetooth read failed ({type(err).__name__})") from err
        finally:
            if client is not None:
                try:
                    async with asyncio.timeout(10):
                        await client.disconnect()
                except Exception:
                    _LOGGER.debug("Mixxo disconnect failed")
        if not data:
            raise UpdateFailed("No readable Mixxo data")
        data["read_errors"] = len(failed)
        data["failed_reads"] = failed
        data["last_success"] = dt_util.utcnow()
        info = bluetooth.async_last_service_info(self.hass, self.address, connectable=True)
        if info is not None:
            data["ble_rssi"] = info.rssi
        await self._update_usage(data)
        return data


async def async_setup_entry(hass, entry):
    coordinator = MixxoCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_reload_entry(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
        return True
    return False


async def async_remove_entry(hass, entry):
    """Removing the integration explicitly also removes its private ledger."""
    await usage_store(hass, entry).async_remove()
