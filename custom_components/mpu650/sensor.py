"""MPU-6050 tilt angle sensors."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import MPUConfigEntry, MPUCoordinator

PARALLEL_UPDATES = 0

SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="x_angle",
        translation_key="x_angle",
        native_unit_of_measurement="°",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
    ),
    SensorEntityDescription(
        key="y_angle",
        translation_key="y_angle",
        native_unit_of_measurement="°",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MPUConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up sensors from a config entry."""
    coordinator = entry.runtime_data.coordinator
    async_add_entities(
        MPUAngleSensor(coordinator, description, entry)
        for description in SENSOR_DESCRIPTIONS
    )


class MPUAngleSensor(CoordinatorEntity[MPUCoordinator], SensorEntity):
    """One of the X/Y tilt angles from the MPU-6050."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: MPUCoordinator,
        description: SensorEntityDescription,
        entry: MPUConfigEntry,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="MPU-6050",
            manufacturer=MANUFACTURER,
            model=MODEL,
        )

    @property
    def available(self) -> bool:
        """Sensor available while the coordinator has a reading."""
        if not super().available or not self.coordinator.data:
            return False
        return self.coordinator.data.get(self.entity_description.key) is not None

    @property
    def native_value(self) -> float | None:
        """Return the current angle in degrees."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self.entity_description.key)
