<p align="center">
  <img src="https://raw.githubusercontent.com/k3mpaxl/pekaway-ha-mpu650/main/custom_components/mpu650/brand/icon@2x.png" width="120" alt="MPU-6050 Tilt Sensor">
</p>

# MPU-6050 Tilt Sensor for Home Assistant

**Is your van level? Ask Home Assistant.**

Read the X and Y tilt of an MPU-6050 accelerometer over I²C, and set the zero point with one button once the van stands level. One of the [Pekaway VAN PI CORE](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant) integrations.

[![Add to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=k3mpaxl&repository=pekaway-ha-mpu650&category=integration)

[![Release](https://img.shields.io/github/v/release/k3mpaxl/pekaway-ha-mpu650)](https://github.com/k3mpaxl/pekaway-ha-mpu650/releases)
[![Validate](https://github.com/k3mpaxl/pekaway-ha-mpu650/actions/workflows/validate.yml/badge.svg)](https://github.com/k3mpaxl/pekaway-ha-mpu650/actions/workflows/validate.yml)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-%E2%89%A52024.12-blue)](https://www.home-assistant.io/)

## Features

- **X and Y tilt** angle sensors
- **Zero-point calibration** with one button – the offsets are stored and survive restarts
- **Switch to enable or disable** the sensor
- **Configurable scan interval** (default 5 s)
- English and German UI

## Why you need it

| ❌ Without | ✅ With |
| :--- | :--- |
| A spirit level you check by eye | Live tilt angles on your dashboard while you park |
| No way to react to a tilting van | Automations on the angle (e.g. a notification) |

## Supported hardware

| Hardware | Notes |
| :--- | :--- |
| MPU-6050 on the I²C bus | default bus `1`; default address `0x69` (105), as on the Pekaway VAN PI CORE board (AD0 pulled high) – use `0x68` (104) if AD0 is low |

Needs Home Assistant 2024.12 or newer, and on the Raspberry Pi `dtparam=i2c_vc=on`, `dtparam=i2c_arm=on` and the `i2c-dev` module – see the [VAN PI CORE setup guide](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant#2-configtxt-anpassen).

## Quick start

1. Click **Add to HACS** above (or HACS → ⋮ → *Custom repositories* → `https://github.com/k3mpaxl/pekaway-ha-mpu650`, category *Integration*), download, restart Home Assistant.
2. **Settings → Devices & Services → Add integration → MPU-6050**, enter the I²C bus and address (the defaults fit the VAN PI CORE board).
3. With the van standing level, press **Calibrate zero point**.

## Entities

| Entity | What it does |
| :--- | :--- |
| `sensor` X tilt, Y tilt | tilt angle in degrees |
| `button` Calibrate zero point | stores the current position as zero |
| `switch` Sensor active | turns the readings on or off |

## Removal

1. **Settings → Devices & Services** → open the integration → **Delete**.
2. Optionally uninstall it in HACS.

## Credits

Continues the `mpu650` component of [maxlin1's Pekaway repository](https://github.com/maxlin1/PekawayVANPICORE_homeassistant), rewritten as a UI-configured integration.

## License

MIT – see [LICENSE](./LICENSE).
