"""Climate platform for the Midea AC integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ATTR_TEMPERATURE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.const import UnitOfTemperature
from midealocal.device import MideaDevice

from .const import (
    CONF_MODEL,
    DEFAULT_MAX_TEMP,
    DEFAULT_MIN_TEMP,
    DEFAULT_TEMPERATURE_STEP,
    DOMAIN,
    FAN_SPEEDS,
    HVAC_MODES,
    SWING_MODES,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Midea AC climate entity."""
    device = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([MideaClimate(device, entry)])


class MideaClimate(ClimateEntity):
    """Representation of a Midea air conditioner."""

    _attr_should_poll = False
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = HVAC_MODES
    _attr_fan_modes = list(FAN_SPEEDS)
    _attr_swing_modes = SWING_MODES
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.FAN_MODE
        | ClimateEntityFeature.SWING_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    def __init__(self, device: MideaDevice, entry: ConfigEntry) -> None:
        """Initialize the climate entity."""
        self._device = device
        self._attr_unique_id = entry.unique_id
        self._attr_name = entry.title
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            name=entry.title,
            manufacturer="Midea",
            model=entry.data.get(CONF_MODEL),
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

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose the raw device attributes for diagnostics."""
        return dict(self._device.attributes)

    @property
    def min_temp(self) -> float:
        """Return the minimum target temperature.

        The device reports its own real (mode-dependent) minimum via its B5
        capability response once connected; fall back to a generic default
        until that first status arrives.
        """
        return float(self._device.get_attribute("min_temperature") or DEFAULT_MIN_TEMP)

    @property
    def max_temp(self) -> float:
        """Return the maximum target temperature (see min_temp docstring)."""
        return float(self._device.get_attribute("max_temperature") or DEFAULT_MAX_TEMP)

    @property
    def target_temperature_step(self) -> float:
        """Return the supported step of target temperature."""
        return float(
            getattr(self._device, "temperature_step", None) or DEFAULT_TEMPERATURE_STEP,
        )

    @property
    def current_temperature(self) -> float | None:
        """Return the current indoor temperature."""
        return self._device.get_attribute("indoor_temperature")

    @property
    def target_temperature(self) -> float | None:
        """Return the target temperature."""
        return self._device.get_attribute("target_temperature")

    @property
    def hvac_mode(self) -> HVACMode:
        """Return the current HVAC mode."""
        if not self._device.get_attribute("power"):
            return HVACMode.OFF
        mode = int(self._device.get_attribute("mode") or 0)
        if 0 <= mode < len(HVAC_MODES):
            return HVAC_MODES[mode]
        return HVACMode.OFF

    @property
    def fan_mode(self) -> str:
        """Return the current fan mode."""
        fan_speed = int(self._device.get_attribute("fan_speed") or 0)
        selected = next(iter(FAN_SPEEDS))
        for name, value in FAN_SPEEDS.items():
            if fan_speed >= value:
                selected = name
        return selected

    @property
    def swing_mode(self) -> str:
        """Return the current swing mode."""
        index = (1 if self._device.get_attribute("swing_vertical") else 0) + (
            2 if self._device.get_attribute("swing_horizontal") else 0
        )
        return SWING_MODES[index]

    async def async_turn_on(self) -> None:
        """Turn the AC on."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            "power",
            True,
        )

    async def async_turn_off(self) -> None:
        """Turn the AC off."""
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            "power",
            False,
        )

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set the HVAC mode."""
        if hvac_mode == HVACMode.OFF:
            await self.async_turn_off()
            return
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            "mode",
            HVAC_MODES.index(hvac_mode),
        )

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the target temperature."""
        if ATTR_TEMPERATURE not in kwargs:
            return
        hvac_mode = kwargs.get(ATTR_HVAC_MODE)
        if hvac_mode == HVACMode.OFF:
            await self.async_turn_off()
            return
        mode = HVAC_MODES.index(hvac_mode) if hvac_mode else None
        await self.hass.async_add_executor_job(
            self._device.set_target_temperature,
            float(kwargs[ATTR_TEMPERATURE]),
            mode,
        )

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        """Set the fan speed."""
        fan_speed = FAN_SPEEDS.get(fan_mode)
        if fan_speed is None:
            return
        await self.hass.async_add_executor_job(
            self._device.set_attribute,
            "fan_speed",
            fan_speed,
        )

    async def async_set_swing_mode(self, swing_mode: str) -> None:
        """Set the swing mode."""
        index = SWING_MODES.index(swing_mode)
        await self.hass.async_add_executor_job(
            self._device.set_swing,
            bool(index & 1),
            bool(index & 2),
        )
