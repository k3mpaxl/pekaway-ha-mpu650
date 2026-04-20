"""DataUpdateCoordinator for the MPU6050 integration."""

from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass, field
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MPU_ACCEL_SCALE,
    STORAGE_KEY,
    STORAGE_VERSION,
)
from .mpu6050 import MPU6050

_LOGGER = logging.getLogger(__name__)


@dataclass
class MPUData:
    """Runtime data for a MPU6050 config entry."""

    driver: MPU6050
    coordinator: MPUCoordinator
    store: Store
    # Offsets are loaded from storage on setup, updated on calibration.
    offsets: dict[str, float] = field(default_factory=lambda: {"x": 0.0, "y": 0.0})
    # Enable flag controlled by the integration's own switch.
    enabled: bool = True


type MPUConfigEntry = ConfigEntry[MPUData]


class MPUCoordinator(DataUpdateCoordinator[dict[str, float | None]]):
    """Poll the MPU6050 and compute X/Y tilt angles."""

    config_entry: MPUConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: MPUConfigEntry,
        driver: MPU6050,
    ) -> None:
        """Initialize."""
        scan_interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}-{entry.entry_id}",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.driver = driver

    async def _async_update_data(self) -> dict[str, float | None]:
        """Read accel XY once and convert to degrees."""
        runtime: MPUData = self.config_entry.runtime_data
        if not runtime.enabled:
            # Return previous state so entities remain available.
            return self.data or {"x_angle": None, "y_angle": None}

        try:
            raw_x, raw_y = await self.hass.async_add_executor_job(
                self.driver.read_accel_xy
            )
        except OSError as err:
            raise UpdateFailed(f"MPU6050 I/O error: {err}") from err

        ox = runtime.offsets.get("x", 0.0)
        oy = runtime.offsets.get("y", 0.0)
        cx = raw_x - ox
        cy = raw_y - oy

        x_angle = math.degrees(math.atan(cx / MPU_ACCEL_SCALE))
        y_angle = math.degrees(math.atan(cy / MPU_ACCEL_SCALE))

        return {
            "x_angle": round(x_angle, 2),
            "y_angle": round(y_angle, 2),
        }

    async def async_calibrate(self, samples: int = 200) -> None:
        """Run a blocking calibration pass and persist the offsets."""
        runtime: MPUData = self.config_entry.runtime_data

        def _calibrate() -> tuple[float, float]:
            acc_x = 0.0
            acc_y = 0.0
            for _ in range(samples):
                x, y = self.driver.read_accel_xy()
                acc_x += x
                acc_y += y
                time.sleep(0.005)
            return acc_x / samples, acc_y / samples

        try:
            x_off, y_off = await self.hass.async_add_executor_job(_calibrate)
        except OSError as err:
            _LOGGER.error("Calibration failed: %s", err)
            raise

        runtime.offsets = {"x": x_off, "y": y_off}
        await runtime.store.async_save(runtime.offsets)
        _LOGGER.info("MPU6050 calibration done: x=%.2f y=%.2f", x_off, y_off)
        # Refresh readings with the new offsets.
        await self.async_request_refresh()


def build_store(hass: HomeAssistant, entry: MPUConfigEntry) -> Store:
    """Return a Store scoped to this config entry."""
    return Store(hass, STORAGE_VERSION, f"{STORAGE_KEY}_{entry.entry_id}")
