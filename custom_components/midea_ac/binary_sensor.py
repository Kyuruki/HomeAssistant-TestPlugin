"""Binary sensor platform for the Midea AC integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from midealocal.device import MideaDevice

from .const import BINARY_SENSOR_ATTRIBUTES, DOMAIN
from .entity import MideaAcEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Midea AC binary sensors supported by this unit."""
    device = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MideaBinarySensor(
            device,
            entry,
            descriptor.attribute,
            descriptor.name,
            descriptor.device_class,
        )
        for descriptor in BINARY_SENSOR_ATTRIBUTES
        if device.get_attribute(descriptor.attribute) is not None
    )


class MideaBinarySensor(MideaAcEntity, BinarySensorEntity):
    """A boolean AC attribute exposed as a binary sensor."""

    def __init__(
        self,
        device: MideaDevice,
        entry: ConfigEntry,
        attribute: str,
        name: str,
        device_class: BinarySensorDeviceClass,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(device, entry, attribute, name)
        self._attr_device_class = device_class

    @property
    def is_on(self) -> bool:
        """Return whether the condition is currently detected."""
        return bool(self._device.get_attribute(self._attribute))
