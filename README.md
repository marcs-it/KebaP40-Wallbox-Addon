# KEBA P40 Wallbox Add-on
Home Assistant add-on providing local communication with the KEBA P40 Wallbox and full MQTT integration.

---

## ☕ Support the Project

<a href="https://buymeacoffee.com/marcsit">
  <img src="https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Support%20the%20Project-f7b42c?style=for-the-badge&logo=buymeacoffee" height="40">
</a>

---

## 📦 Installation

### 🔖 Release
The latest stable version is available in the Home Assistant Add-on Store after adding this repository.

---

### 🚀 Add Repository Automatically

Click the button below to add this repository directly to your Home Assistant instance:

[![Open your Home Assistant instance and add this repository.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon/?repository_url=https://github.com/marcs-it/KebaP40-Wallbox-Addon)

---

### 🛠 Add Repository Manually

1. Open **Settings → Add-ons → Add-on Store**  
2. Click the **three dots (⋮)** in the top right  
3. Select **Repositories**  
4. Add the following URL:  
   `https://github.com/marcs-it/KebaP40-Wallbox-Addon`  
5. Click **Add**  
6. Refresh the page  
7. Search for **KEBA P40 Wallbox Add-on**  
8. Click **Install**

---

## ⚙️ Configuration

Before starting the add-on, you will need the following information:

### 🔑 1. Wallbox IP Address  
The local IP address of your KEBA P40 Wallbox (e.g., `http://<wallbox-ip>`).

### 🔢 2. Wallbox Serial Number  
Available in the KEBA web interface:

1. Open your browser  
2. Navigate to: `http://<wallbox-ip>`  
3. Log in  
4. The serial number / Wallbox ID is shown under **Overview / System**

### 🔐 3. Username & Password  
Credentials for the KEBA web interface.

### 📨 4. MQTT Credentials  
If you use Mosquitto inside Home Assistant:

- Host: `core-mosquitto`  
- Port: `1883`  
- Username/Password: your MQTT user  

---

## ▶️ Start the Add-on

1. Save your configuration  
2. Start the add-on  
3. Check the logs  
4. Home Assistant will automatically load all sensors, switches, and buttons via MQTT Discovery

---

## 🧪 Features

After successful installation, the following features are available:

- Start / Stop charging  
- Availability (ON/OFF)  
- Phase switching (1 / 3 phases)  
- PV optimization  
- Fast charging mode  
- Charging power (kW)  
- Max / Min current  
- Session data  
- PV status  
- Temperature, voltage, and current per phase  
- And more

![Entities Screenshot](keba_p40/entities1.png)

![Entities Screenshot](keba_p40/entities2.png)

![Entities Screenshot](keba_p40/entities3.png)