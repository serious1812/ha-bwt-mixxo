"""Integration-logic tests using lightweight fakes, NOT a running HA core."""
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import types
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

ROOT = Path(__file__).parents[1] / "custom_components" / "bwt_mixxo"
NOW = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)
ADDRESS = "00:11:22:33:44:55"


class FakeCoordinator:
    def __init__(self, hass, logger, **kwargs):
        self.hass = hass
        self.data = {}
        self.last_update_success = True


class FakeEntity:
    def __init__(self, coordinator):
        self.coordinator = coordinator

    @property
    def available(self):
        return self.coordinator.last_update_success


class FakeStore:
    def __init__(self, *args):
        self.async_load = AsyncMock(return_value=None)
        self.async_save = AsyncMock()
        self.async_remove = AsyncMock()


class FakeUpdateFailed(Exception):
    pass


def module(name, **attrs):
    result = types.ModuleType(name)
    result.__dict__.update(attrs)
    return result


class CoordinatorTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.bt = module("homeassistant.components.bluetooth",
                         async_ble_device_from_address=Mock(return_value=object()),
                         async_last_service_info=Mock(return_value=types.SimpleNamespace(rssi=-60)))
        self.connect = AsyncMock()
        dt = module("homeassistant.util.dt", now=lambda: NOW, utcnow=lambda: NOW,
                    as_utc=lambda d: d.astimezone(timezone.utc))
        mocks = {
            "bleak": module("bleak", BleakClient=object),
            "bleak_retry_connector": module("bleak_retry_connector", establish_connection=self.connect),
            "homeassistant": module("homeassistant"),
            "homeassistant.components": module("homeassistant.components", bluetooth=self.bt),
            "homeassistant.components.bluetooth": self.bt,
            "homeassistant.components.sensor": module("homeassistant.components.sensor", SensorEntity=type("SensorEntity", (), {})),
            "homeassistant.components.binary_sensor": module("homeassistant.components.binary_sensor", BinarySensorEntity=type("BinarySensorEntity", (), {})),
            "homeassistant.const": module("homeassistant.const", EntityCategory=types.SimpleNamespace(DIAGNOSTIC="diagnostic")),
            "homeassistant.core": module("homeassistant.core", callback=lambda f: f),
            "homeassistant.helpers": module("homeassistant.helpers"),
            "homeassistant.helpers.event": module("homeassistant.helpers.event", async_track_time_change=Mock()),
            "homeassistant.helpers.storage": module("homeassistant.helpers.storage", Store=FakeStore),
            "homeassistant.helpers.update_coordinator": module("homeassistant.helpers.update_coordinator",
                DataUpdateCoordinator=FakeCoordinator, CoordinatorEntity=FakeEntity, UpdateFailed=FakeUpdateFailed),
            "homeassistant.util": module("homeassistant.util", dt=dt),
            "homeassistant.util.dt": dt,
        }
        ctx = patch.dict(sys.modules, mocks)
        ctx.start()
        self.addCleanup(ctx.stop)
        spec = importlib.util.spec_from_file_location(
            "_test_mixxo", ROOT / "__init__.py", submodule_search_locations=[str(ROOT)])
        self.mixxo = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = self.mixxo
        spec.loader.exec_module(self.mixxo)
        self.entry = types.SimpleNamespace(data={"address": ADDRESS}, options={"usage_enabled": True}, entry_id="test")
        self.coordinator = self.mixxo.MixxoCoordinator(types.SimpleNamespace(), self.entry)
        self.client = types.SimpleNamespace(read_gatt_char=AsyncMock(), disconnect=AsyncMock())
        self.connect.return_value = self.client
        self.sample = (1000, 3000)
        self.failed = set()
        self.client.read_gatt_char.side_effect = self.read

    async def read(self, uuid):
        key = uuid[4:8]
        if key in self.failed:
            raise OSError("fake read failure")
        values = {
            "0503": {"flow": {"1": {"totFlow": self.sample[0]}, "2": {"totFlow": self.sample[1]}}},
            "0403": {"batPct": 34, "batV": 3723},
            "0401": {"1": {"totCap": 3000000, "expDate": "29.07.2027"}},
            "0402": {"1": {"remCapacity": 2114428, "remCapacityPct": 70, "remCapacityDays": 333}},
            "0201": {"devState": 2000, "activeStates": [2000], "fwRev": "1.5.0+7", "productCode": "PRIVATE"},
            "0104": {"ssid": "PRIVATE_WIFI", "rssi": -51},
            "0202": {"waterStagnation": False},
            "0204": {"fotaStatus": 0},
        }
        return json.dumps(values[key]).encode() + b"\0"

    async def refresh(self):
        self.coordinator.data = await self.coordinator._async_update_data()
        return self.coordinator.data

    async def test_poll_order_and_disconnect(self):
        data = await self.refresh()
        self.assertEqual([x.args[0][4:8] for x in self.client.read_gatt_char.await_args_list],
                         list(self.mixxo.READ_KEYS))
        self.client.disconnect.assert_awaited_once()
        self.assertEqual(data["read_errors"], 0)
        self.assertTrue(self.coordinator.usage_ok)

    async def test_partial_read_and_catch_up(self):
        await self.refresh()
        self.failed = {"0503"}
        self.sample = (1500, 3500)
        data = await self.refresh()
        self.assertEqual(data["failed_reads"], ["0503"])
        self.assertNotIn("0503", data)
        self.assertFalse(self.coordinator.usage_ok)
        self.failed = set()
        await self.refresh()
        self.assertEqual(self.coordinator.ledger.value("day", "total", NOW), 500)

    async def test_failed_storage_does_not_commit_or_duplicate(self):
        await self.refresh()
        self.sample = (1500, 3500)
        self.coordinator.store.async_save.side_effect = OSError("disk")
        await self.refresh()
        self.assertFalse(self.coordinator.usage_ok)
        self.assertEqual(self.coordinator.ledger.value("day", "total", NOW), 0)
        self.coordinator.store.async_save.side_effect = None
        await self.refresh()
        self.assertEqual(self.coordinator.ledger.value("day", "total", NOW), 500)
        await self.refresh()
        self.assertEqual(self.coordinator.ledger.value("day", "total", NOW), 500)

    async def test_no_proxy_raises_update_failed(self):
        self.bt.async_ble_device_from_address.return_value = None
        with self.assertRaises(FakeUpdateFailed):
            await self.refresh()
        self.connect.assert_not_awaited()

    async def test_no_reads_raises_but_disconnects(self):
        self.failed = set(self.mixxo.READ_KEYS)
        with self.assertRaises(FakeUpdateFailed):
            await self.refresh()
        self.client.disconnect.assert_awaited_once()

    async def test_entity_keys_precision_and_diagnostics(self):
        from _test_mixxo import sensor, binary_sensor, diagnostics
        await self.refresh()
        entities = {spec[0]: sensor.MixxoSensor(self.coordinator, spec) for spec in sensor.SENSORS}
        self.assertEqual(entities["flow1"]._attr_unique_id, ADDRESS + "_flow1")
        self.assertEqual(entities["flow1"]._attr_suggested_display_precision, 1)
        self.assertEqual(entities["remaining"].native_value, 2114.428)
        self.assertEqual(entities["voltage"].native_value, 3.723)
        self.assertEqual(entities["unfiltered"].native_value, 2)
        self.assertFalse(binary_sensor.Stagnation(self.coordinator).is_on)
        self.assertTrue(binary_sensor.MixxoWarning(self.coordinator, "battery_warning", ("0403", "batPct"), 35).is_on)
        self.assertEqual(sensor.MixxoUsageSensor(self.coordinator, "filtered", "day").native_value, 0)
        self.coordinator.hass.data = {"bwt_mixxo": {"test": self.coordinator}}
        diag = json.dumps(await diagnostics.async_get_config_entry_diagnostics(self.coordinator.hass, self.entry))
        for private in (ADDRESS, "PRIVATE", "totFlow", "productCode"):
            self.assertNotIn(private, diag)

    async def test_translation_coverage_and_no_duplicate_ids(self):
        from _test_mixxo import sensor
        sensors = [s[0] for s in sensor.SENSORS] + ["filter_status"] + [
            f"usage_{k}_{p}" for k in sensor.KINDS for p in sensor.PERIODS]
        self.assertEqual(len(sensors), len(set(sensors)))
        self.assertEqual(set(s[0] for s in sensor.SENSORS), {
            "battery", "voltage", "capacity", "remaining", "remaining_pct", "days", "expiry",
            "flow1", "flow2", "rssi", "firmware", "remote_firmware", "hardware", "status",
            "unfiltered", "filtered_share", "ble_rssi", "last_success", "product_code",
            "expiry_days", "active_states", "read_errors",
        })

        for language in ("en", "de"):
            d = json.loads((ROOT / "translations" / f"{language}.json").read_text())
            self.assertEqual(set(d["entity"]["sensor"]), set(sensors))
            self.assertEqual(
                set(d["entity"]["sensor"]["filter_status"]["state"]),
                set(sensor.FILTER_STATUS_OPTIONS),
            )
            self.assertEqual(set(d["entity"]["binary_sensor"]), {
                "stagnation", "battery_warning", "filter_warning", "expiry_warning"})

    async def test_filter_status_entity_and_unavailable_recovery(self):
        from _test_mixxo import sensor
        await self.refresh()
        entity = sensor.MixxoFilterStatusSensor(self.coordinator)
        raw_spec = next(spec for spec in sensor.SENSORS if spec[0] == "status")
        raw = sensor.MixxoSensor(self.coordinator, raw_spec)
        self.assertEqual(entity._attr_unique_id, ADDRESS + "_filter_status")
        self.assertEqual(entity._attr_device_class, "enum")
        self.assertEqual(entity._attr_options, ["ok", "warning", "replacement_required"])
        self.assertTrue(entity.available)
        self.assertEqual(entity.native_value, "ok")
        self.assertEqual(raw.native_value, 2000)
        self.coordinator.data["0402"]["1"]["remCapacityPct"] = 9
        self.assertEqual(entity.native_value, "warning")
        self.assertEqual(raw.native_value, 2000)
        self.coordinator.last_update_success = False
        self.assertFalse(entity.available)
        self.coordinator.last_update_success = True
        self.failed = {"0402"}
        await self.refresh()
        self.assertFalse(entity.available)
        self.assertIsNone(entity.native_value)
        self.assertEqual(raw.native_value, 2000)
        self.failed = set()
        await self.refresh()
        self.assertTrue(entity.available)
        self.assertEqual(entity.native_value, "ok")

    async def test_filter_status_always_added_and_usage_choice_preserved(self):
        from _test_mixxo import sensor
        await self.refresh()
        self.coordinator.hass.data = {"bwt_mixxo": {"test": self.coordinator}}
        add_entities = Mock()
        await sensor.async_setup_entry(self.coordinator.hass, self.entry, add_entities)
        entities = add_entities.call_args.args[0]
        self.assertEqual(len(entities), 32)
        self.assertEqual(len({e._attr_unique_id for e in entities}), 32)
        self.assertIn(ADDRESS + "_filter_status", {e._attr_unique_id for e in entities})
        self.coordinator.usage_enabled = False
        await sensor.async_setup_entry(self.coordinator.hass, self.entry, add_entities)
        entities = add_entities.call_args.args[0]
        self.assertEqual(len(entities), 23)
        self.assertIn(ADDRESS + "_filter_status", {e._attr_unique_id for e in entities})
