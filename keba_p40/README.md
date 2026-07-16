# KEBA P40 Wallbox Add-on
Home Assistant Add-on for KEBA P40 Wallbox communication and MQTT integration.

![Supports aarch64 Architecture](https://img.shields.io/badge/aarch64-Supported-blue)
![Supports amd64 Architecture](https://img.shields.io/badge/amd64-Supported-blue)

<a href="https://buymeacoffee.com/marcsit">
  <img src="https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Support%20the%20Project-f7b42c?style=for-the-badge&logo=buymeacoffee" height="40">
</a>

---

## About

This add-on provides a stable and efficient communication layer between Home Assistant and the **KEBA P40 Wallbox API** as well as the **M-TEC Wallbox API**.  
It exposes all relevant charging and system information through MQTT and integrates seamlessly with Home Assistant via MQTT Discovery.

### KEBA P40 / M-TEC API Communication

The add-on communicates with the local KEBA/M-TEC API to retrieve:

- Live status data (charging power, current, phases, temperature)
- Session information (energy, duration, start/stop)
- Configuration parameters (maxCurrent, state, error codes)

All data is processed and made available as Home Assistant entities.

### MQTT Integration

All information is published to MQTT topics and automatically discovered by Home Assistant:

- Full MQTT Discovery support
- Status and availability topics
- Control commands (Start/Stop charging, maxCurrent, reboot)
