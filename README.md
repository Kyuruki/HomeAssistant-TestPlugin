# HomeAssistant-TestPlugin — Midea AC

A Home Assistant custom integration that lets you control a Midea (or Midea-OEM) air
conditioner locally over your LAN, exposed as a `climate` entity: power, HVAC mode,
target temperature, fan speed, and swing.

It uses the [`midea-local`](https://github.com/midea-lan/midea-local) library for the
device protocol. Your Midea cloud account is only used once, during setup, to discover
your devices and fetch the local encryption keys — after that, control is fully local
(`local_push`, no cloud dependency at runtime).

## Installation

### HACS (custom repository)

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
