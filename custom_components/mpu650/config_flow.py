"""Config flow for the MPU-6050 integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from smbus2 import SMBus

from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv

from .const import (
    CONF_I2C_ADDRESS,
    CONF_I2C_BUS,
    DEFAULT_I2C_BUS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MPU_ADDR_DEFAULT,
)
from .coordinator import MPUConfigEntry

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_I2C_BUS, default=DEFAULT_I2C_BUS): cv.positive_int,
        vol.Required(CONF_I2C_ADDRESS, default=MPU_ADDR_DEFAULT): vol.All(
            cv.positive_int, vol.Range(min=0x03, max=0x77)
        ),
    }
)

OPTIONS_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(
            cv.positive_int, vol.Range(min=1, max=60)
        ),
    }
)


def _probe(bus_num: int, address: int) -> None:
    """Probe the MPU at the given bus/address. Raises OSError on failure."""
    bus = SMBus(bus_num)
    try:
        bus.read_byte(address)
    finally:
        bus.close()


class MPUConfigFlow(ConfigFlow, domain=DOMAIN):
    """Config flow for MPU-6050."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Initial setup step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            bus_num = user_input[CONF_I2C_BUS]
            address = user_input[CONF_I2C_ADDRESS]

            unique_id = f"{bus_num}-0x{address:02x}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()

            try:
                await self.hass.async_add_executor_job(_probe, bus_num, address)
            except OSError as err:
                _LOGGER.warning(
                    "MPU-6050 probe failed on bus %s, 0x%02x: %s",
                    bus_num,
                    address,
                    err,
                )
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error probing MPU-6050")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=f"MPU-6050 @ 0x{address:02x}",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_SCHEMA,
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Allow the user to change I²C bus / address for an existing entry."""
        errors: dict[str, str] = {}
        entry = self._get_reconfigure_entry()

        if user_input is not None:
            bus_num = user_input[CONF_I2C_BUS]
            address = user_input[CONF_I2C_ADDRESS]

            unique_id = f"{bus_num}-0x{address:02x}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_mismatch(reason="wrong_device")

            try:
                await self.hass.async_add_executor_job(_probe, bus_num, address)
            except OSError as err:
                _LOGGER.warning("MPU-6050 reconfigure probe failed: %s", err)
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error probing MPU-6050")
                errors["base"] = "unknown"
            else:
                return self.async_update_reload_and_abort(entry, data=user_input)

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_SCHEMA, entry.data
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: MPUConfigEntry) -> MPUOptionsFlow:
        """Return the options flow handler."""
        return MPUOptionsFlow()


class MPUOptionsFlow(OptionsFlow):
    """Options flow for MPU-6050 (scan interval)."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = {
            CONF_SCAN_INTERVAL: self.config_entry.options.get(
                CONF_SCAN_INTERVAL,
                self.config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ),
        }

        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(OPTIONS_SCHEMA, current),
        )
