"""Synchronous MPU-6050 driver. All methods block — always call from executor."""

from __future__ import annotations

import logging
import time

from smbus2 import SMBus

from .const import (
    MPU_ACCEL_XOUT_H,
    MPU_ACCEL_YOUT_H,
    MPU_PWR_MGMT_1,
)

_LOGGER = logging.getLogger(__name__)


class MPU6050:
    """Minimal MPU-6050 wrapper for X/Y tilt sensing."""

    def __init__(self, bus_num: int, address: int) -> None:
        """Initialize driver — does not open the bus yet."""
        self._bus_num = bus_num
        self._address = address
        self._bus: SMBus | None = None

    def open(self) -> None:
        """Open the I2C bus and wake the device. Blocking."""
        self._bus = SMBus(self._bus_num)
        self._bus.read_byte(self._address)
        # Wake up from sleep mode.
        self._bus.write_byte_data(self._address, MPU_PWR_MGMT_1, 0x00)
        time.sleep(0.05)

    def close(self) -> None:
        """Close the I2C bus."""
        if self._bus is not None:
            try:
                self._bus.close()
            except Exception as err:  # noqa: BLE001
                _LOGGER.debug("Error closing SMBus: %s", err)
            self._bus = None

    def _read_raw(self, reg: int) -> int:
        """Read a signed 16-bit value from two sequential registers."""
        if self._bus is None:
            raise OSError("MPU6050 bus is not open")
        high = self._bus.read_byte_data(self._address, reg)
        low = self._bus.read_byte_data(self._address, reg + 1)
        value = (high << 8) | low
        if value >= 0x8000:
            value -= 0x10000
        return value

    def read_accel_xy(self) -> tuple[int, int]:
        """Return raw accel X, Y (signed 16-bit)."""
        return (
            self._read_raw(MPU_ACCEL_XOUT_H),
            self._read_raw(MPU_ACCEL_YOUT_H),
        )
