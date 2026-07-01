"""Config flow for the Midea AC integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from midealocal.cloud import MideaCloud, get_midea_cloud
from midealocal.const import ProtocolVersion
from midealocal.devices import device_selector
from midealocal.discover import discover

from .const import (
    AC_DEVICE_TYPE,
    CONF_CLOUD_NAME,
    CONF_DEVICE_ID,
    CONF_IP_ADDRESS,
    CONF_KEY,
    CONF_MODEL,
    CONF_PORT,
    CONF_PROTOCOL,
    CONF_SUBTYPE,
    CONF_TOKEN,
    DEFAULT_CLOUD_NAME,
    DOMAIN,
    SUPPORTED_CLOUDS,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_CLOUD_NAME, default=DEFAULT_CLOUD_NAME): vol.In(
            SUPPORTED_CLOUDS,
        ),
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): str,
    },
)


class MideaAcConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Midea AC."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._cloud: MideaCloud | None = None
        self._appliances: dict[int, dict[str, Any]] = {}

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle the cloud account login step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            session = async_get_clientsession(self.hass)
            cloud = get_midea_cloud(
                user_input[CONF_CLOUD_NAME],
                session,
                user_input[CONF_USERNAME],
                user_input[CONF_PASSWORD],
            )
            try:
                logged_in = await cloud.login()
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error logging in to Midea cloud")
                logged_in = False

            if not logged_in:
                errors["base"] = "invalid_auth"
            else:
                self._cloud = cloud
                appliances = await self._async_list_ac_appliances(cloud)
                if not appliances:
                    errors["base"] = "no_devices_found"
                else:
                    self._appliances = appliances
                    return await self.async_step_select_device()

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_SCHEMA,
            errors=errors,
        )

    async def _async_list_ac_appliances(
        self,
        cloud: MideaCloud,
    ) -> dict[int, dict[str, Any]]:
        """List AC appliances on the account that are not yet configured."""
        existing_device_ids = {
            entry.data[CONF_DEVICE_ID] for entry in self._async_current_entries()
        }
        appliances: dict[int, dict[str, Any]] = {}
        homes = await cloud.list_home()
        for home_id in (homes or {}):
            home_appliances = await cloud.list_appliances(home_id)
            for appliance_id, info in (home_appliances or {}).items():
                if info.get("type") != AC_DEVICE_TYPE:
                    continue
                if appliance_id in existing_device_ids:
                    continue
                appliances[appliance_id] = info
        return appliances

    async def async_step_select_device(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle device selection and local key resolution."""
        errors: dict[str, str] = {}
        if user_input is not None:
            appliance_id = int(user_input[CONF_DEVICE_ID])
            result = await self._async_try_create_entry(appliance_id)
            if result is not None:
                return result
            errors["base"] = "cannot_connect"

        device_choices = {
            str(appliance_id): f"{info.get('name') or 'Midea AC'} ({info.get('model') or appliance_id})"
            for appliance_id, info in self._appliances.items()
        }

        return self.async_show_form(
            step_id="select_device",
            data_schema=vol.Schema(
                {vol.Required(CONF_DEVICE_ID): vol.In(device_choices)},
            ),
            errors=errors,
        )

    async def _async_try_create_entry(
        self,
        appliance_id: int,
    ) -> ConfigFlowResult | None:
        """Discover the device on the LAN and resolve working local credentials."""
        assert self._cloud is not None
        info = self._appliances[appliance_id]

        found = await self.hass.async_add_executor_job(discover, [AC_DEVICE_TYPE], None)
        device_info = found.get(appliance_id)
        if device_info is None:
            return None

        protocol = ProtocolVersion(device_info["protocol"])
        keys = await self._cloud.get_cloud_keys(appliance_id)

        for candidate in keys.values():
            device = await self.hass.async_add_executor_job(
                device_selector,
                "",
                appliance_id,
                AC_DEVICE_TYPE,
                device_info["ip_address"],
                device_info["port"],
                candidate["token"],
                candidate["key"],
                protocol,
                device_info["model"],
                0,
                "",
            )
            if device is None:
                continue
            connected = await self.hass.async_add_executor_job(
                device.connect,
                True,
            )
            await self.hass.async_add_executor_job(device.close_socket)
            if not connected:
                continue

            await self.async_set_unique_id(str(appliance_id))
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=info.get("name") or f"Midea AC {appliance_id}",
                data={
                    CONF_DEVICE_ID: appliance_id,
                    CONF_IP_ADDRESS: device_info["ip_address"],
                    CONF_PORT: device_info["port"],
                    CONF_TOKEN: candidate["token"],
                    CONF_KEY: candidate["key"],
                    CONF_MODEL: device_info["model"],
                    CONF_SUBTYPE: 0,
                    CONF_PROTOCOL: int(protocol),
                },
            )

        return None
