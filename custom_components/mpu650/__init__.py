"""The MPU-6050 integration."""

from __future__ import annotations

import logging

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import (
    CONF_I2C_ADDRESS,
    CONF_I2C_BUS,
    DEFAULT_I2C_BUS,
    MPU_ADDR_DEFAULT,
    PLATFORMS,
)
from .coordinator import MPUConfigEntry, MPUCoordinator, MPUData, build_store
from .mpu6050 import MPU6050

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: MPUConfigEntry) -> bool:
    """Set up MPU6050 from a config entry."""
    bus_num = entry.data.get(CONF_I2C_BUS, DEFAULT_I2C_BUS)
    address = entry.data.get(CONF_I2C_ADDRESS, MPU_ADDR_DEFAULT)

    driver = MPU6050(bus_num, address)
    try:
        await hass.async_add_executor_job(driver.open)
    except OSError as err:
        raise ConfigEntryNotReady(
            f"Cannot open MPU6050 on bus {bus_num} at 0x{address:02x}: {err}"
        ) from err

    store = build_store(hass, entry)
    stored = await store.async_load() or {}
    runtime = MPUData(
        driver=driver,
        coordinator=MPUCoordinator(hass, entry, driver),
        store=store,
        offsets={
            "x": float(stored.get("x", 0.0)),
            "y": float(stored.get("y", 0.0)),
        },
    )
    entry.runtime_data = runtime

    await runtime.coordinator.async_config_entry_first_refresh()

    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MPUConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await hass.async_add_executor_job(entry.runtime_data.driver.close)
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: MPUConfigEntry) -> None:
    """Reload after options change."""
    await hass.config_entries.async_reload(entry.entry_id)
