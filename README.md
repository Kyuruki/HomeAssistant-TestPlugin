# HomeAssistant-TestPlugin — Midea AC

[![Open your Home Assistant instance and open this repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Kyuruki&repository=HomeAssistant-TestPlugin&category=integration)

A Home Assistant custom integration that lets you control a Midea (or Midea-OEM) air
conditioner locally over your LAN. Exposes:

- a `climate` entity: power, HVAC mode, target temperature (min/max read from the AC's
  own reported capabilities), fan speed, and swing
- switches for extra features your unit supports (eco mode, sleep mode, boost mode,
  comfort mode, screen display, self clean, and more)
- sensors for indoor/outdoor temperature, indoor humidity, energy consumption,
  realtime power, and error code
- selects for horizontal/vertical airflow angle
- a number entity for fine-grained fan speed
- a fan entity for the fresh-air module, if your unit has one

Only entities for features your specific unit actually reports are created — you won't
see, say, a fresh-air fan entity if your AC doesn't have that module.

It uses the [`midea-local`](https://github.com/midea-lan/midea-local) library for the
device protocol. Your Midea cloud account is only used once, during setup, to discover
your devices and fetch the local encryption keys — after that, control is fully local
(`local_push`, no cloud dependency at runtime).

## Installation

### HACS (custom repository)

Click the badge above to open HACS with this repository pre-filled, or add it manually:

1. In HACS, add this repository as a custom repository (type: Integration).
2. Install "Midea AC" and restart Home Assistant.

### Manual

1. Copy `custom_components/midea_ac` into your Home Assistant `config/custom_components/`
   directory.
2. Restart Home Assistant.

## Setup

1. Go to **Settings → Devices & Services → Add Integration** and search for **Midea AC**.
2. Sign in with the account you use in the Midea Air / MSmartHome / NetHome Plus app.
3. Select the air conditioner to add. It must already be online and connected to the
   same network as Home Assistant.

Repeat "Add Integration" for each additional unit.

## Supported cloud accounts

- NetHome Plus (default)
- Midea Air
- SmartHome (MSmartHome)
- 美的美居 (Midea China)
  c
  a
