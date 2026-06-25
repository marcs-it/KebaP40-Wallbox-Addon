# KebaP40-Wallbox-Addon
Home Assistant Add-on for KEBA Wallbox P40 communication and MQTT integration.

![Supports aarch64 Architecture](https://img.shields.io/badge/aarch64-Supported-blue)
![Supports amd64 Architecture](https://img.shields.io/badge/amd64-Supported-blue)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Donate-yellow)](https://buymeacoffee.com/marcsit)

## About
Dieses Add-on stellt eine stabile und performante Kommunikationsschicht zwischen Home Assistant, 
der **KEBA P40 Wallbox API** sowie der **M-TEC Wallbox API** bereit.  
Es integriert über MQTT alle Entitäten in Home Assistant.

### Kommunikation mit KEBA P40 bzw M-Tec Wallbox API
Das Add-on nutzt die lokale KEBA API, um:
- Live-Statusdaten (Ladeleistung, Stromstärke, Phasen, Temperatur)
- Session-Daten (Energie, Dauer, Start/Stop)
- Konfigurationsparameter (maxCurrent, State, Fehlercodes)
abzufragen und bereitzustellen.

### MQTT Integration
Alle Daten werden über MQTT an Home Assistant übertragen:
- automatische MQTT Discovery
- Status- und Availability-Topics
- Steuerbefehle (Start/Stop, maxCurrent, Reboot)
