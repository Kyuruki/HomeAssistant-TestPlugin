"""The Midea AC integration."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from midealocal.const import ProtocolVersion
from midealocal.devices import device_selector

from .const import (
    AC_DEVICE_TYPE,
    CONF_DEVICE_ID,
    CONF_IP_ADDRESS,
    CONF_KEY,
    CONF_MODEL,
    CONF_PORT,
    CONF_PROTOCOL,
    CONF_SUBTYPE,
    CONF_TOKEN,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.CLIMATE,
    Platform.SWITCH,
    Platform.BINARY_SENSOR,
    Platform.SENSOR,
    Platform.SELECT,
    Platform.NUMBER,
    Platform.FAN,
]

# How long to wait for the device's first real status push (which includes
# its capability response) before setting up entity platforms. The non-climate
# platforms only create an entity for attributes the device actually reports,
# so setting them up before any status has arrived would see nothing but
# constructor defaults and skip creating most of them.
FIRST_STATUS_TIMEOUT = 15


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Midea AC from a config entry."""
    data = entry.data

    device = await hass.async_add_executor_job(
        device_selector,
        entry.title,
        data[CONF_DEVICE_ID],
        AC_DEVICE_TYPE,
        data[CONF_IP_ADDRESS],
        data[CONF_PORT],
        data[CONF_TOKEN],
        data[CONF_KEY],
        ProtocolVersion(data[CONF_PROTOCOL]),
        data[CONF_MODEL],
        data[CONF_SUBTYPE],
        "",
    )
    if device is None:
        raise ConfigEntryNotReady(
            f"Unsupported Midea device type for entry {entry.title}",
        )

    # Starts the device's background thread, which connects (retrying
    # indefinitely if the AC is temporarily offline) and then keeps polling /
    # pushing status updates for as long as the config entry is loaded.
    await hass.async_add_executor_job(device.open)
    await _async_wait_for_first_status(hass, device, entry.title)

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = device

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_wait_for_first_status(
    hass: HomeAssistant,
    device: Any,
    title: str,
) -> None:
    """Wait briefly for the device's first status push after connecting.

    Best-effort only: if the device is slow to respond, entity platform
    setup proceeds anyway using whatever attributes are available so far.
    """
    first_update = asyncio.Event()

    def _on_first_update(_status: dict[str, Any]) -> None:
        hass.loop.call_soon_threadsafe(first_update.set)

    device.register_update(_on_first_update)
    try:
        async with asyncio.timeout(FIRST_STATUS_TIMEOUT):
            await first_update.wait()
    except TimeoutError:
        _LOGGER.debug(
            "Timed out waiting for the first status update from %s",
            title,
        )
    finally:
        device.unregister_update(_on_first_update)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        device = hass.data[DOMAIN].pop(entry.entry_id)
        await hass.async_add_executor_job(device.close)
    return unload_ok
