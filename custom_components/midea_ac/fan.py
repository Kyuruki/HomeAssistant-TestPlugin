"""Fan platform for the Midea AC integration's optional fresh-air module."""

from __future__ import annotations

from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from midealocal.device import MideaDevice

from .const import DOMAIN
from .entity import MideaAcEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the fresh air fan entity, if this unit reports the module."""
    device = hass.data[DOMAIN][entry.entry_id]
    has_fresh_air = (
        device.get_attribute("fresh_air_1") is not None
        or device.get_attribute("fresh_air_2") is not None
    )
    if has_fresh_air:
        async_add_entities([MideaFreshAirFan(device, entry)])


class MideaFreshAirFan(MideaAcEntity, FanEntity):
    """Fresh air module exposed as a fan entity."""

    _attr_icon = "mdi:fan"
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    def __init__(self, device: MideaDevice, entry: ConfigEntry) -> None:
        """Initialize the fresh air fan."""
        super().__init__(device, entry, "fresh_air_power", "Fresh Air")

    @property
    def is_on(self) -> bool:
        """Return whether the fresh air module is on."""
        return bool(self._device.get_attribute("fresh_air_power"))

    @property
    def percentage(self) -> int:
        """Return the current fresh air fan speed percentage."""
        return int(self._device.get_attribute("fresh_air_fan_speed") or 0)

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,  # noqa: ARG002
        **kwargs: Any,  # noqa: ARG002
    ) -> None:
        """Turn the fresh air module on, optionally at a given percentage."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            "fresh_air_power",
            True,
        )
        if percentage is not None:
            await self.async_set_percentage(percentage)

    async def async_turn_off(self, **kwargs: Any) -> None:  # noqa: ARG002
        """Turn the fresh air module off."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            "fresh_air_power",
            False,
        )

    async def async_set_percentage(self, percentage: int) -> None:
        """Set the fresh air fan speed percentage."""
        if percentage == 0:
            await self.async_turn_off()
            return
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            "fresh_air_fan_speed",
            percentage,
        )
