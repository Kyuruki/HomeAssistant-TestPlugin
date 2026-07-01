"""Constants for the Midea AC integration."""

from typing import NamedTuple

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.climate import HVACMode
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfEnergy, UnitOfPower, UnitOfTemperature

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


class SwitchDescriptor(NamedTuple):
    """Describes a boolean AC attribute exposed as a switch entity."""

    attribute: str
    name: str
    icon: str


class BinarySensorDescriptor(NamedTuple):
    """Describes a boolean AC attribute exposed as a binary sensor entity."""

    attribute: str
    name: str
    device_class: BinarySensorDeviceClass


class SensorDescriptor(NamedTuple):
    """Describes a read-only AC attribute exposed as a sensor entity."""

    attribute: str
    name: str
    device_class: str | None
    unit: str | None
    state_class: SensorStateClass | None
    icon: str | None


class SelectDescriptor(NamedTuple):
    """Describes an AC attribute exposed as a select entity."""

    attribute: str
    name: str
    options_attribute: str
    icon: str


# Power/swing_vertical/swing_horizontal are intentionally omitted: they are
# already controlled through the climate entity itself.
SWITCH_ATTRIBUTES = [
    SwitchDescriptor("aux_heating", "Aux Heating", "mdi:heat-wave"),
    SwitchDescriptor("boost_mode", "Boost Mode", "mdi:turbine"),
    SwitchDescriptor("breezeless", "Breezeless", "mdi:tailwind"),
    SwitchDescriptor("comfort_mode", "Comfort Mode", "mdi:alpha-c-circle"),
    SwitchDescriptor("dry", "Dry", "mdi:air-filter"),
    SwitchDescriptor("eco_mode", "ECO Mode", "mdi:leaf-circle"),
    SwitchDescriptor("frost_protect", "Frost Protect", "mdi:snowflake-alert"),
    SwitchDescriptor("indirect_wind", "Indirect Wind", "mdi:tailwind"),
    SwitchDescriptor("natural_wind", "Natural Wind", "mdi:tailwind"),
    SwitchDescriptor("prompt_tone", "Prompt Tone", "mdi:bell"),
    SwitchDescriptor(
        "screen_display",
        "Screen Display",
        "mdi:television-ambient-light",
    ),
    SwitchDescriptor(
        "screen_display_alternate",
        "Screen Display Alternate",
        "mdi:television-ambient-light",
    ),
    SwitchDescriptor("sleep_mode", "Sleep Mode", "mdi:power-sleep"),
    SwitchDescriptor("out_silent", "Outdoor Silent Mode", "mdi:hvac-off"),
    SwitchDescriptor("smart_eye", "Smart Eye", "mdi:eye"),
    SwitchDescriptor("anion", "Anion", "mdi:vanish"),
    SwitchDescriptor("sound", "Sound", "mdi:volume-high"),
    SwitchDescriptor("self_clean", "Self Clean", "mdi:air-filter"),
]

BINARY_SENSOR_ATTRIBUTES = [
    BinarySensorDescriptor(
        "full_dust",
        "Full of Dust",
        BinarySensorDeviceClass.PROBLEM,
    ),
]

SENSOR_ATTRIBUTES = [
    SensorDescriptor(
        "indoor_humidity",
        "Indoor Humidity",
        SensorDeviceClass.HUMIDITY,
        PERCENTAGE,
        SensorStateClass.MEASUREMENT,
        None,
    ),
    SensorDescriptor(
        "indoor_temperature",
        "Indoor Temperature",
        SensorDeviceClass.TEMPERATURE,
        UnitOfTemperature.CELSIUS,
        SensorStateClass.MEASUREMENT,
        None,
    ),
    SensorDescriptor(
        "outdoor_temperature",
        "Outdoor Temperature",
        SensorDeviceClass.TEMPERATURE,
        UnitOfTemperature.CELSIUS,
        SensorStateClass.MEASUREMENT,
        None,
    ),
    SensorDescriptor(
        "total_energy_consumption",
        "Total Energy Consumption",
        SensorDeviceClass.ENERGY,
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorStateClass.TOTAL_INCREASING,
        None,
    ),
    SensorDescriptor(
        "current_energy_consumption",
        "Current Energy Consumption",
        SensorDeviceClass.ENERGY,
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorStateClass.TOTAL_INCREASING,
        None,
    ),
    SensorDescriptor(
        "realtime_power",
        "Realtime Power",
        SensorDeviceClass.POWER,
        UnitOfPower.WATT,
        SensorStateClass.MEASUREMENT,
        None,
    ),
    SensorDescriptor(
        "pmv",
        "Predicted Mean Vote",
        None,
        None,
        SensorStateClass.MEASUREMENT,
        "mdi:thermometer-lines",
    ),
    SensorDescriptor(
        "error_code",
        "Error Code",
        None,
        None,
        None,
        "mdi:alert-box",
    ),
]

SELECT_ATTRIBUTES = [
    SelectDescriptor(
        "wind_lr_angle",
        "Airflow Horizontal",
        "wind_lr_angles",
        "mdi:pan-horizontal",
    ),
    SelectDescriptor(
        "wind_ud_angle",
        "Airflow Vertical",
        "wind_ud_angles",
        "mdi:pan-vertical",
    ),
]

FAN_SPEED_PERCENT_MIN = 1
FAN_SPEED_PERCENT_MAX = 100
FAN_SPEED_PERCENT_STEP = 1
