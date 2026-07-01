"""Constants for the Midea AC integration."""

from homeassistant.components.climate import HVACMode

DOMAIN = "midea_ac"

CONF_CLOUD_NAME = "cloud_name"
CONF_DEVICE_ID = "device_id"
CONF_IP_ADDRESS = "ip_address"
CONF_PORT = "port"
CONF_TOKEN = "token"
CONF_KEY = "key"
CONF_MODEL = "model"
CONF_SUBTYPE = "subtype"
CONF_PROTOCOL = "protocol"

SUPPORTED_CLOUDS = ["NetHome Plus", "Midea Air", "SmartHome", "美的美居"]
DEFAULT_CLOUD_NAME = "NetHome Plus"

AC_DEVICE_TYPE = 0xAC

# List index doubles as the protocol "mode" integer sent to the device.
HVAC_MODES = [
    HVACMode.OFF,
    HVACMode.AUTO,
    HVACMode.COOL,
    HVACMode.DRY,
    HVACMode.HEAT,
    HVACMode.FAN_ONLY,
]

FAN_SILENT = "silent"
FAN_LOW = "low"
FAN_MEDIUM = "medium"
FAN_HIGH = "high"
FAN_FULL_SPEED = "full_speed"
FAN_AUTO = "auto"

FAN_SPEEDS = {
    FAN_SILENT: 20,
    FAN_LOW: 40,
    FAN_MEDIUM: 60,
    FAN_HIGH: 80,
    FAN_FULL_SPEED: 100,
    FAN_AUTO: 102,
}

SWING_OFF = "off"
SWING_VERTICAL = "vertical"
SWING_HORIZONTAL = "horizontal"
SWING_BOTH = "both"

SWING_MODES = [SWING_OFF, SWING_VERTICAL, SWING_HORIZONTAL, SWING_BOTH]

DEFAULT_MIN_TEMP = 16
DEFAULT_MAX_TEMP = 30
DEFAULT_TEMPERATURE_STEP = 0.5
