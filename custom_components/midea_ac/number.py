"""Number platform for the Midea AC integration."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from midealocal.device import MideaDevice

from .const import (
    DOMAIN,
    FAN_SPEED_PERCENT_MAX,
    FAN_SPEED_PERCENT_MIN,
    FAN_SPEED_PERCENT_STEP,
)
from .entity import MideaAcEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Midea AC fan speed percent number entity."""
    device = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([MideaFanSpeedNumber(device, entry)])


class MideaFanSpeedNumber(MideaAcEntity, NumberEntity):
    """Raw fan speed exposed as a 1-100 number for fine-grained control.

    Note this mirrors the raw "fan_speed" attribute directly (0-102, where
    102 means auto) rather than a true percentage conversion: setting a
    named fan mode from the climate entity (e.g. auto) can push this above
    its own declared max, same as the reference midea_ac_lan integration.
    """

    _attr_icon = "mdi:fan"
    _attr_native_min_value = FAN_SPEED_PERCENT_MIN
    _attr_native_max_value = FAN_SPEED_PERCENT_MAX
    _attr_native_step = FAN_SPEED_PERCENT_STEP

    def __init__(self, device: MideaDevice, entry: ConfigEntry) -> None:
        """Initialize the number entity."""
        super().__init__(device, entry, "fan_speed", "Fan Speed Percent")

    @property
    def native_value(self) -> float | None:
        """Return the current raw fan speed value."""
        return self._device.get_attribute(self._attribute)

    async def async_set_native_value(self, value: float) -> None:
        """Set the raw fan speed value."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            self._attribute,
            int(value),
        )
