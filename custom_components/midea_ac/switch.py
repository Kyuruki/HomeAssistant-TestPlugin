"""Switch platform for the Midea AC integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SWITCH_ATTRIBUTES
from .entity import MideaAcEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Midea AC switches supported by this unit."""
    device = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MideaSwitch(device, entry, descriptor.attribute, descriptor.name, descriptor.icon)
        for descriptor in SWITCH_ATTRIBUTES
        if device.get_attribute(descriptor.attribute) is not None
    )


class MideaSwitch(MideaAcEntity, SwitchEntity):
    """A boolean AC feature exposed as a switch."""

    def __init__(
        self,
        device: Any,
        entry: ConfigEntry,
        attribute: str,
        name: str,
        icon: str,
    ) -> None:
        """Initialize the switch."""
        super().__init__(device, entry, attribute, name)
        self._attr_icon = icon

    @property
    def is_on(self) -> bool:
        """Return whether the feature is currently on."""
        return bool(self._device.get_attribute(self._attribute))

    async def async_turn_on(self, **kwargs: Any) -> None:  # noqa: ARG002
        """Turn the feature on."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            self._attribute,
            True,
        )

    async def async_turn_off(self, **kwargs: Any) -> None:  # noqa: ARG002
        """Turn the feature off."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            self._attribute,
            False,
        )
