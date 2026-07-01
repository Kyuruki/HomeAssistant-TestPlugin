"""Select platform for the Midea AC integration."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from midealocal.device import MideaDevice

from .const import DOMAIN, SELECT_ATTRIBUTES
from .entity import MideaAcEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Midea AC selects supported by this unit."""
    device = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MideaSelect(
            device,
            entry,
            descriptor.attribute,
            descriptor.name,
            descriptor.options_attribute,
            descriptor.icon,
        )
        for descriptor in SELECT_ATTRIBUTES
        if device.get_attribute(descriptor.attribute) is not None
    )


class MideaSelect(MideaAcEntity, SelectEntity):
    """An AC attribute with a fixed set of named options exposed as a select."""

    def __init__(
        self,
        device: MideaDevice,
        entry: ConfigEntry,
        attribute: str,
        name: str,
        options_attribute: str,
        icon: str,
    ) -> None:
        """Initialize the select."""
        super().__init__(device, entry, attribute, name)
        self._options_attribute = options_attribute
        self._attr_icon = icon

    @property
    def options(self) -> list[str]:
        """Return the list of option labels reported by the device."""
        return list(getattr(self._device, self._options_attribute))

    @property
    def current_option(self) -> str | None:
        """Return the currently selected option label."""
        return self._device.get_attribute(self._attribute)

    async def async_select_option(self, option: str) -> None:
        """Select an option."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            self._attribute,
            option,
        )
