# KebaP40-Wallbox-Addon
Home Assistant Add-on for KEBA Wallbox P40 communication and MQTT integration.

## Support the Project
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Donate-yellow)](https://buymeacoffee.com/marcsit)

# 📦 Installation

## 🔖 Release  
Die aktuelle stabile Version findest du im Add-on Store, nachdem du das Repository hinzugefügt hast.

---

## 🚀 Repository automatisch hinzufügen  
Klicke auf den Button, um das Repository direkt in Home Assistant hinzuzufügen:

[![Open your Home Assistant instance and add this repository.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon/?repository_url=https://github.com/marcs-it/KebaP40-Wallbox-Addon)


## 🛠 Repository manuell hinzufügen

1. Öffne **Einstellungen → Add-ons → Add-on Store**  
2. Klicke oben rechts auf die **drei Punkte (⋮)**  
3. Wähle **Repositories**  
4. Füge folgende URL ein: https://github.com/marcs-it/KebaP40-Wallbox-Addon
   bzw. bei private repository bei mir GitHub in haos app einfügen via -> https://ghp_xxxxxxx@github.com/marcs-it/KebaP40-Wallbox-Addon

5. Klicke auf **Hinzufügen**  
6. Lade die Seite neu  
7. Suche nach **KEBA P40 Wallbox Add-on**  
8. Klicke auf **Installieren**

---

## ⚙️ Konfiguration

Bevor du das Add-on startest, benötigst du folgende Informationen:

### 🔑 1. Wallbox IP-Adresse  
Die IP deiner KEBA‑Wallbox im lokalen Netzwerk, z. B.: http://wallbox-ip


### 🔢 2. Seriennummer der Wallbox  
Diese findest du im Webinterface der Wallbox:

1. Browser öffnen  
2. Aufrufen: http://wallbox-ip
3. Einloggen  
4. Seriennummer/WallboxID steht im Dashboard oder unter **Overview / System**

### 🔐 3. Benutzername & Passwort  
Das sind die Login‑Daten für das KEBA‑Webinterface.

### 📨 4. MQTT‑Zugangsdaten  
Falls du Mosquitto im Home Assistant nutzt:

- Host: `core-mosquitto`
- Port: `1883`
- Benutzer/Passwort: dein MQTT‑User

---

## ▶️ Starten

1. Konfiguration speichern  
2. Add-on starten  
3. Logs prüfen  
4. Home Assistant lädt automatisch alle Sensoren, Schalter und Buttons über MQTT Discovery

---

## 🧪 Funktionen nach Installation

Nach erfolgreicher Installation stehen dir u. a. folgende Funktionen zur Verfügung:

- Start/Stop Charging  
- Availability (ON/OFF)  
- Phasenumschaltung (1/3 Phasen)  
- PV‑Optimierung  
- Fast Charging  
- Charging Power (kW)  
- Max/Min Current  
- Session‑Daten  
- PV‑Status  
- Temperatur, Spannung, Strom pro Phase  
- uvm.



