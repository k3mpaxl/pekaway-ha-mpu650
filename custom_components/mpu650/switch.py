"""Enable / disable switch for MPU-6050 polling."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import MPUConfigEntry

PARALLEL_UPDATES = 1

ENABLE_DESCRIPTION = SwitchEntityDescription(
    key="enable",
    translation_key="enable",
    icon="mdi:axis-arrow",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MPUConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the enable switch."""
    async_add_entities([MPUEnableSwitch(entry)])


class MPUEnableSwitch(SwitchEntity):
    """Switch that enables or disables MPU6050 polling."""

    _attr_has_entity_name = True
    entity_description = ENABLE_DESCRIPTION

    def __init__(self, entry: MPUConfigEntry) -> None:
        """Initialize."""
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_enable"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="MPU-6050",
            manufacturer=MANUFACTURER,
            model=MODEL,
        )

    @property
    def is_on(self) -> bool:
        """Return current state."""
        return self._entry.runtime_data.enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Resume polling."""
        self._entry.runtime_data.enabled = True
        await self._entry.runtime_data.coordinator.async_request_refresh()
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Pause polling."""
        self._entry.runtime_data.enabled = False
        self.async_write_ha_state()
