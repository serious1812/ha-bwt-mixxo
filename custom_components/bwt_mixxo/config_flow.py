"""Set up a locally reachable Mixxo and its options."""
import re

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.core import callback

from .const import DOMAIN, option


class MixxoFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return MixxoOptionsFlow()

    async def async_step_bluetooth(self, discovery_info):
        self.address = discovery_info.address.upper()
        await self.async_set_unique_id(self.address)
        self._abort_if_unique_id_configured()
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(
                title="BWT Mixxo",
                data={"address": self.address, "usage_enabled": user_input["usage_enabled"]},
            )
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({vol.Required("usage_enabled", default=True): bool}),
        )

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            self.address = user_input["address"].strip().upper()
            if not re.fullmatch(r"(?:[0-9A-F]{2}:){5}[0-9A-F]{2}", self.address):
                errors["address"] = "invalid_address"
            elif bluetooth.async_ble_device_from_address(
                self.hass, self.address, connectable=True
            ):
                await self.async_set_unique_id(self.address)
                self._abort_if_unique_id_configured()
                return await self.async_step_confirm()
            else:
                errors["base"] = "not_found"
        return self.async_show_form(
            step_id="user", data_schema=vol.Schema({vol.Required("address"): str}),
            errors=errors,
        )


class MixxoOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        entry = self.config_entry
        def number(key, low, high):
            return (
                vol.Required(key, default=option(entry, key)),
                vol.All(vol.Coerce(int), vol.Range(min=low, max=high)),
            )
        fields = dict([
            number("scan_interval", 30, 3600),
            number("battery_threshold", 0, 100),
            number("filter_threshold", 0, 100),
            number("expiry_threshold", 0, 365),
        ])
        fields[vol.Required("usage_enabled", default=option(entry, "usage_enabled"))] = bool
        return self.async_show_form(step_id="init", data_schema=vol.Schema(fields))
