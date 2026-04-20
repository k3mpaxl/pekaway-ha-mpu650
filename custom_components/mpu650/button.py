"""Calibration trigger button for the MPU-6050 integration."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import MPUConfigEntry

PARALLEL_UPDATES = 1

CALIBRATE_DESCRIPTION = ButtonEntityDescription(
    key="calibrate",
    translation_key="calibrate",
    icon="mdi:compass-rose",
    entity_category=EntityCategory.CONFIG,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MPUConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the calibrate button."""
    async_add_entities([MPUCalibrateButton(entry)])


class MPUCalibrateButton(ButtonEntity):
    """Press to run a calibration pass on the MPU-6050."""

    _attr_has_entity_name = True
    entity_description = CALIBRATE_DESCRIPTION

    def __init__(self, entry: MPUConfigEntry) -> None:
        """Initialize."""
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_calibrate"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="MPU-6050",
            manufacturer=MANUFACTURER,
            model=MODEL,
        )

    async def async_press(self) -> None:
        """Run a calibration pass."""
        await self._entry.runtime_data.coordinator.async_calibrate()
