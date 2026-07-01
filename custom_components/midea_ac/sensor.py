"""Sensor platform for the Midea AC integration."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from midealocal.device import MideaDevice

from .const import DOMAIN, SENSOR_ATTRIBUTES
from .entity import MideaAcEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Midea AC sensors supported by this unit."""
    device = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MideaSensor(
            device,
            entry,
            descriptor.attribute,
            descriptor.name,
            descriptor.device_class,
            descriptor.unit,
            descriptor.state_class,
            descriptor.icon,
        )
        for descriptor in SENSOR_ATTRIBUTES
        if device.get_attribute(descriptor.attribute) is not None
    )


class MideaSensor(MideaAcEntity, SensorEntity):
    """A read-only AC attribute exposed as a sensor."""

    def __init__(
        self,
        device: MideaDevice,
        entry: ConfigEntry,
        attribute: str,
        name: str,
        device_class: str | None,
        unit: str | None,
        state_class: SensorStateClass | None,
        icon: str | None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(device, entry, attribute, name)
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        self._attr_state_class = state_class
        if icon is not None:
            self._attr_icon = icon

    @property
    def native_value(self) -> float | int | str | None:
        """Return the current attribute value."""
        return self._device.get_attribute(self._attribute)
