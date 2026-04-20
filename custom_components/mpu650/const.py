"""Constants for the MPU6050 integration."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "mpu650"
PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.SWITCH, Platform.BUTTON]

MANUFACTURER = "InvenSense"
MODEL = "MPU-6050"

# ---- MPU-6050 I²C registers ---------------------------------------------
MPU_ADDR_DEFAULT = 0x69  # VAN PI CORE board has AD0 pulled high
MPU_PWR_MGMT_1 = 0x6B
MPU_ACCEL_XOUT_H = 0x3B
MPU_ACCEL_YOUT_H = 0x3D
MPU_ACCEL_SCALE = 16384.0  # ±2g default

DEFAULT_I2C_BUS = 1
DEFAULT_SCAN_INTERVAL = 5  # seconds

# ---- Configuration keys --------------------------------------------------
CONF_I2C_BUS = "i2c_bus"
CONF_I2C_ADDRESS = "i2c_address"

# ---- Storage (calibration offsets) --------------------------------------
STORAGE_VERSION = 1
STORAGE_KEY = "mpu650_calibration"  # hass.config.path(.storage/mpu650_calibration)

# ---- Signals / dispatcher keys ------------------------------------------
SIGNAL_CALIBRATION_DONE = "mpu650_calibration_done"
