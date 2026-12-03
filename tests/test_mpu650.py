"""Tests for the MPU-6050 integration: config flow, options flow, setup."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.mpu650.const import CONF_I2C_ADDRESS, CONF_I2C_BUS, DOMAIN

DATA = {CONF_I2C_BUS: 1, CONF_I2C_ADDRESS: 0x69}


class FakeMPU:
    """Stands in for the MPU-6050 driver (no I2C bus in the test run)."""

    def __init__(self, bus_num: int, address: int) -> None:
        self.opened = False

    def open(self) -> None:
        self.opened = True

    def close(self) -> None:
        self.opened = False

    def read_accel_xy(self) -> tuple[int, int]:
        return (2000, -1000)


def _entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN, unique_id="1-0x69", title="MPU-6050 @ 0x69", data=DATA
    )


async def test_user_flow_creates_entry(hass: HomeAssistant) -> None:
    """Bus and address are probed, then the entry is created."""
    with patch("custom_components.mpu650.config_flow._probe"):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "user"}
        )
        assert result["type"] is FlowResultType.FORM
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], DATA
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == DATA


async def test_user_flow_reports_missing_sensor(hass: HomeAssistant) -> None:
    """A probe error shows the form again with ``cannot_connect``."""
    with patch("custom_components.mpu650.config_flow._probe", side_effect=OSError):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "user"}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], DATA
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}


async def test_options_flow_saves_scan_interval(hass: HomeAssistant) -> None:
    """The options dialog opens and stores the scan interval."""
    entry = _entry()
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SCAN_INTERVAL: 10}
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {CONF_SCAN_INTERVAL: 10}


async def test_setup_creates_entities_and_unloads(
    hass: HomeAssistant, hass_storage: dict
) -> None:
    """Setup reads the tilt, creates the entities and unloads cleanly."""
    entry = _entry()
    entry.add_to_hass(hass)

    with patch("custom_components.mpu650.MPU6050", FakeMPU):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        assert entry.state is ConfigEntryState.LOADED
        sensors = hass.states.async_all("sensor")
        assert len(sensors) == 2
        assert all(s.state not in ("unknown", "unavailable") for s in sensors)
        assert len(hass.states.async_entity_ids("switch")) == 1
        assert len(hass.states.async_entity_ids("button")) == 1
        driver = entry.runtime_data.driver
        assert driver.opened

        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.NOT_LOADED
    assert not driver.opened


async def test_calibration_button_stores_offsets(
    hass: HomeAssistant, hass_storage: dict
) -> None:
    """Pressing the calibration button averages the readings and persists them."""
    entry = _entry()
    entry.add_to_hass(hass)

    with (
        patch("custom_components.mpu650.MPU6050", FakeMPU),
        patch("custom_components.mpu650.coordinator.time.sleep"),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        button = hass.states.async_entity_ids("button")[0]
        await hass.services.async_call(
            "button", "press", {"entity_id": button}, blocking=True
        )
        await hass.async_block_till_done()

    assert entry.runtime_data.offsets == {"x": 2000.0, "y": -1000.0}
    for sensor in hass.states.async_all("sensor"):
        assert float(sensor.state) == 0.0
