"""Shared entity base for the Midea AC integration's non-climate platforms."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity import DeviceInfo, Entity
from midealocal.device import MideaDevice

from .const import DOMAIN


class MideaAcEntity(Entity):
    """Base entity wired to the device's push-update callback."""

    _attr_should_poll = False

    def __init__(
        self,
        device: MideaDevice,
        entry: ConfigEntry,
        attribute: str,
        name: str,
    ) -> None:
        """Initialize the entity."""
        self._device = device
        self._attribute = attribute
        self._attr_unique_id = f"{entry.unique_id}_{attribute}"
        self._attr_name = f"{entry.title} {name}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
        )

    async def async_added_to_hass(self) -> None:
        """Register the device push-update callback."""
        self._device.register_update(self._handle_device_update)

    async def async_will_remove_from_hass(self) -> None:
        """Unregister the device push-update callback."""
        self._device.unregister_update(self._handle_device_update)

    def _handle_device_update(self, status: dict[str, Any]) -> None:  # noqa: ARG002
        """Handle a push update from the device (may run on a worker thread)."""
        self.schedule_update_ha_state()
