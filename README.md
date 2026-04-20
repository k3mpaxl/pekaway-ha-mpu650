# MPU-6050 Tilt Sensor — Home Assistant Integration

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-%E2%89%A52024.10-blue)](https://www.home-assistant.io/)
[![Validate](https://github.com/k3mpaxl/pekaway-ha-mpu650/actions/workflows/validate.yml/badge.svg)](https://github.com/k3mpaxl/pekaway-ha-mpu650/actions/workflows/validate.yml)

Read tilt angles from an **MPU-6050** accelerometer/gyroscope on the I²C bus. Includes a zero-point calibration button.

> Part of the [Pekaway VAN PI CORE](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant) integration family.

## Features

- **X and Y tilt** angle sensors
- **Zero-point calibration** button entity (offsets stored persistently)
- **Enable/disable** sensor switch
- Configurable scan interval

## Prerequisites

| | |
|---|---|
| **Hardware** | MPU-6050 on I²C bus |
| **Raspberry Pi** | `dtparam=i2c_vc=on`, `dtparam=i2c_arm=on` and `i2c-dev` module in `config.txt` |
| **Home Assistant** | ≥ 2024.10 |

> See the [VAN PI CORE setup guide](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant#2-configtxt-anpassen) for detailed `config.txt` and I²C instructions.

## Installation via HACS

1. **HACS** → **Integrations** → three dots → **Custom repositories**
2. Add: `https://github.com/k3mpaxl/pekaway-ha-mpu650` → **Integration**
3. Install **MPU-6050 Tilt Sensor**, restart Home Assistant.

## Setup

1. **Settings → Devices & Services → + Add Integration**
2. Search for **MPU-6050**
3. Enter I²C bus (default `1`) and address (default `0x68` = 104)

## Removal

1. **Settings → Devices & Services** → click the integration → **Delete**
2. Optionally uninstall via HACS.

## License

MIT — see [LICENSE](./LICENSE).
