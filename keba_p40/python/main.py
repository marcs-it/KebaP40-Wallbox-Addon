import time
import json
from keba_api import KebaAPI
from mqtt_publisher import MQTTPublisher
import os

# ---------------------------------------------------------
# CONFIG AUS UMGEBUNGSVARIABLEN (HA ADD-ON)
# ---------------------------------------------------------

cfg = {
    "wallbox_ip": os.getenv("WALLBOX_IP"),
    "wallbox_id": os.getenv("WALLBOX_ID"),
    "username": os.getenv("WALLBOX_USER"),
    "password": os.getenv("WALLBOX_PASS"),
    "mqtt_host": os.getenv("MQTT_HOST"),
    "mqtt_port": int(os.getenv("MQTT_PORT")),
    "mqtt_user": os.getenv("MQTT_USER"),
    "mqtt_pass": os.getenv("MQTT_PASS"),
    "poll_interval": int(os.getenv("POLL_INTERVAL", "5"))
}

def log_status(msg):
    print(msg)
    mqtt.publish_status(msg)

def to_hours(minutes):
    return round(minutes / 60, 2)

def to_kwh(wh):
    return round(wh / 1000, 3)

def to_ampere(A):
    return round(A / 1000, 2)

#with open("/config/wallbox/config.json") as f:
#    cfg = json.load(f)

api = KebaAPI(cfg, status_callback=log_status)
mqtt = MQTTPublisher(cfg)
last_sent_max_avail = None

wallbox_id = cfg["wallbox_id"]

LMGMT_POLL_INTERVAL = 30
last_lmgmt_poll = 0

def safe_get(endpoint, default=None):
    try:
        return api.get(endpoint)
    except Exception as e:
        log_status(f"API error at {endpoint}: {e}")
        return default if default is not None else {}

def get_last_session_id():
    sessions = safe_get("sessions", {})
    if "sessions" in sessions and len(sessions["sessions"]) > 0:
        return sessions["sessions"][0]["id"]
    return None

# -----------------------------
# MQTT HANDLERS
# -----------------------------

def on_phase_toggle(client, userdata, msg):
    topic = msg.topic
    if topic.endswith("set_1_phase"):
        phases = 1
    elif topic.endswith("set_3_phases"):
        phases = 3
    else:
        log_status(f"Unknown phase command: {topic}")
        return

    log_status(f"Setting phases to {phases}")
    api.set_phases(wallbox_id, phases)

mqtt.subscribe_phase_toggle(on_phase_toggle)
mqtt.publish_button("Set 1 Phase", "set_1_phase", "wallbox/command/set_phases/set_1_phase")
mqtt.publish_button("Set 3 Phases", "set_3_phases", "wallbox/command/set_phases/set_3_phases")

def on_set_price(client, userdata, msg):
    try:
        raw = msg.payload.decode()
        price = f"{float(raw):.3f}"
        log_status(f"Setting price to {price} €/kWh")
        api.set_price(price)
    except Exception as e:
        log_status(f"Set price error: {e}")

mqtt.subscribe_set_price(on_set_price)
mqtt.publish_number("Preis pro kWh", "price_per_kwh", "wallbox/command/set_price", 0.01, 1.00, 0.001, "€/kWh")

def on_lmgmt_number(client, userdata, msg):
    try:
        key = msg.topic.split("/")[-1]
        value = int(float(msg.payload.decode()))
        log_status(f"Setting LMGMT number {key} = {value}")
        api.set_lmgmt(key, value)
        mqtt.client.publish(f"wallbox/{key}/state", value, retain=True)
    except Exception as e:
        log_status(f"LMGMT number error: {e}")

mqtt.subscribe_lmgmt_number(on_lmgmt_number)

def on_lmgmt_switch(client, userdata, msg):
    try:
        key = msg.topic.split("/")[-1]
        raw = msg.payload.decode().lower()
        value = raw in ["1", "true", "on"]
        log_status(f"Setting LMGMT switch {key} = {value}")
        api.set_lmgmt(key, value)
    except Exception as e:
        log_status(f"LMGMT switch error: {e}")

mqtt.subscribe_lmgmt_switch(on_lmgmt_switch)

def on_lmgmt_select(client, userdata, msg):
    try:
        key = msg.topic.split("/")[-1]
        value = msg.payload.decode()
        log_status(f"Setting LMGMT select {key} = {value}")
        api.set_lmgmt(key, value)
        mqtt.client.publish(f"wallbox/{key}/state", value, retain=True)
    except Exception as e:
        log_status(f"LMGMT select error: {e}")

mqtt.subscribe_lmgmt_select(on_lmgmt_select)

def on_lmgmt_kw(client, userdata, msg):
    try:
        kw = float(msg.payload.decode())
        box_data = safe_get(f"wallboxes/{wallbox_id}", {})
        phases = box_data.get("maxPhases", 3)
        ampere = int((kw * 1000) / (230 * phases))
        milliamp = ampere * 1000
        log_status(f"Setting charging power {kw} kW → {ampere} A → {milliamp} mA")
        api.set_lmgmt("max_available_current", milliamp)
        mqtt.client.publish("wallbox/charging_power_kw/state", kw, retain=True)
        mqtt.client.publish("wallbox/max_available_current/state", milliamp, retain=True)
    except Exception as e:
        log_status(f"KW handler error: {e}")

mqtt.client.subscribe("wallbox/lmgmt/set_number/charging_power_kw")
mqtt.client.message_callback_add("wallbox/lmgmt/set_number/charging_power_kw", on_lmgmt_kw)

def on_start_charging(client, userdata, msg):
    log_status("Starting charging…")
    api.start_charging(wallbox_id)

def on_stop_charging(client, userdata, msg):
    log_status("Stopping charging…")
    api.stop_charging(wallbox_id)

def on_availability(client, userdata, msg):
    raw = msg.payload.decode().lower()
    available = raw in ["on", "true", "1"]
    log_status(f"Setting availability to {available}")
    api.set_availability(wallbox_id, available)

def on_reboot(client, userdata, msg):
    log_status("Rebooting Wallbox…")
    ok = api.reboot_wallbox(wallbox_id)
    if ok:
        log_status("Wallbox reboot command sent successfully")
    else:
        log_status("Wallbox reboot failed")
def on_unlock(client, userdata, msg):
    log_status("Unlocking Wallbox…")
    ok = api.unlock_wallbox(wallbox_id)
    if ok:
        log_status("Wallbox unlock command sent successfully")
    else:
        log_status("Wallbox unlock failed")
        
mqtt.client.subscribe("wallbox/command/reboot")
mqtt.client.message_callback_add("wallbox/command/reboot", on_reboot)
mqtt.client.subscribe("wallbox/command/unlock")
mqtt.client.message_callback_add("wallbox/command/unlock", on_unlock)
# Start/Stop Charging
mqtt.client.subscribe("wallbox/command/start_charging")
mqtt.client.message_callback_add("wallbox/command/start_charging", on_start_charging)
mqtt.client.subscribe("wallbox/command/stop_charging")
mqtt.client.message_callback_add("wallbox/command/stop_charging", on_stop_charging)
# Availability
mqtt.client.subscribe("wallbox/command/availability")
mqtt.client.message_callback_add("wallbox/command/availability", on_availability)

mqtt.publish_select(
    "Phase Toggle Source",
    "connector_phase_source",
    "wallbox/lmgmt/set_select/connector_phase_source",
    ["CPM_PROFILES", "CPM_DIR_CTRL", "MODBUS", "UDP"]
)

mqtt.publish_number("Max Available Current", "max_available_current",
                    "wallbox/lmgmt/set_number/max_available_current", 6000, 16000, 1000, "mA")
mqtt.publish_number("Charging Power (kW)", "charging_power_kw",
                    "wallbox/lmgmt/set_number/charging_power_kw", 1, 11, 0.5, "kW")
mqtt.publish_number("Min Default Current", "min_default_current",
                    "wallbox/lmgmt/set_number/min_default_current", 6000, 16000, 1000, "mA")
mqtt.publish_switch("Fast Charging", "fast_charging_enable",
                    "wallbox/lmgmt/set_switch/fast_charging_enable")
mqtt.publish_switch("Fast Charging Button", "fast_charging_button_enable",
                    "wallbox/lmgmt/set_switch/fast_charging_button_enable")
mqtt.publish_switch("PV Optimization", "pv_enable",
                    "wallbox/lmgmt/set_switch/pv_enable")
mqtt.publish_number("PV Minimum Share", "pv_min_share",
                    "wallbox/lmgmt/set_number/pv_min_share", 0, 100, 1, "%")
mqtt.publish_number("PV Delay", "pv_delay",
                    "wallbox/lmgmt/set_number/pv_delay", 1, 600, 1, "s")

mqtt.publish_button("Start Charging", "start_charging", "wallbox/command/start_charging")
mqtt.publish_button("Stop Charging", "stop_charging", "wallbox/command/stop_charging")
mqtt.publish_switch("Wallbox Availability", "availability", "wallbox/command/availability")

# -----------------------------
# MAIN LOOP
# -----------------------------

while True:
    try:
        loop_start = time.time()

        # 1. Wallbox state
        state = safe_get(f"wallboxes/{wallbox_id}/state", {})
        operating_state = state.get("state", "UNKNOWN")
        mqtt.publish_sensor("Wallbox Operating State", "operating_state", "", operating_state)
        # Availability Sync
        availability_state = "ON" if operating_state != "UNAVAILABLE" else "OFF"
        mqtt.client.publish("wallbox/availability/state", availability_state, retain=True)

        # 1.1 Metering
        box = safe_get(f"wallboxes/{wallbox_id}", {})
        meter = box.get("meter", {})
        phase_used = box.get("phaseUsed", "")

        mqtt.publish_sensor("Phases Used", "phases_used", "", phase_used)
        mqtt.publish_sensor("Meter Value", "meter_value", "kWh", to_kwh(meter.get("meterValue", 0) / 1000))
        mqtt.publish_sensor("Active Power", "active_power", "W", meter.get("totalActivePower", 0) / 1000)
        mqtt.publish_sensor("Current Offered", "current_offered", "mA", meter.get("currentOffered", 0))
        mqtt.publish_sensor("Temperature", "temperature", "°C", meter.get("temperature", 0) / 100)

        plugged_text = "Eingesteckt" if box.get("vehiclePlugged") else "Nicht eingesteckt"
        session_text = "Aktiv" if box.get("sessionActive") else "Inaktiv"
        mqtt.publish_sensor("Vehicle Plugged", "vehicle_plugged", "", plugged_text)
        mqtt.publish_sensor("Session Active", "session_active", "", session_text)

        # Phase details
        lines = meter.get("lines", [])
        for line in lines:
            phase = line.get("socketPhase")
            mqtt.publish_sensor(f"{phase} Current", f"{phase}_current", "A", to_ampere(line.get("current", 0)))
            mqtt.publish_sensor(f"{phase} Voltage", f"{phase}_voltage", "V", line.get("voltage", 0))

        # 2. Sessions stats
        stats = safe_get("sessions/stats", {})
        mqtt.publish_sensor("Total Charged Energy", "total_energy", "kWh",
                            to_kwh(stats.get("totalChargedEnergy", 0)))
        mqtt.publish_sensor("Interval Duration", "interval_duration", "h",
                            to_hours(stats.get("intervalDuration", 0) / 1000))

        # 3. Last session
        last_id = get_last_session_id()
        if last_id:
            session = safe_get(f"sessions/{last_id}", {})
            mqtt.publish_sensor("Last Session Energy", "last_session_energy", "kWh",
                                to_kwh(session.get("energyConsumed", 0) / 1000))
            mqtt.publish_sensor("Last Session Duration", "last_session_duration", "min",
                                to_hours(session.get("duration", 0) / 1000))
            mqtt.publish_sensor("Last Session Reason", "last_session_reason", "",
                                session.get("terminationReason", ""))
            mqtt.publish_sensor("Max Current", "max_current", "A", to_ampere(box.get("maxCurrent", 0)))
            mqtt.publish_sensor("Min Current", "min_current", "A", to_ampere(box.get("minCurrent", 0)))
            mqtt.publish_sensor("Active Session ID", "active_session_id", "", last_id)

            totalprice = box.get("totalPrice", 0)
            mqtt.publish_sensor("Total price", "total_price", "€", totalprice)

        # 4. Price config
        price_cfg = safe_get("configs/system/price", {})
        price_raw = price_cfg.get("configs", [{}])[0].get("value", "0")
        try:
            price_val = float(price_raw)
        except:
            price_val = 0.0
        mqtt.publish_sensor("Price per kWh", "price_per_kwh", "€/kWh", price_val)
        mqtt.client.publish("wallbox/price_per_kwh/state", price_val, retain=True)

        # 5. PV Status
        pv = safe_get("configs/lmgmt/pvstatus", {})
        pv_status = pv.get("pvStatus", "UNKNOWN")
        time_left = pv.get("timeLeftSec", 0)
        mqtt.publish_sensor("PV Status", "pv_status", "", pv_status)
        mqtt.publish_sensor("PV Time Left", "pv_time_left", "s", time_left)

        # 6. LMGMT Polling
        now = time.time()
        if now - last_lmgmt_poll > LMGMT_POLL_INTERVAL:
            last_lmgmt_poll = now

            fc = safe_get("configs/lmgmt/fast_charging_enable", {})
            fc_raw = fc.get("configs", [{}])[0].get("value", "false").lower()
            fc_bool = fc_raw == "true"
            mqtt.publish_sensor("Fast Charging Enabled", "fast_charging_enabled", "", "ON" if fc_bool else "OFF")
            mqtt.client.publish("wallbox/fast_charging_enable/state",
                                "ON" if fc_bool else "OFF", retain=True)

            fcb = safe_get("configs/lmgmt/fast_charging_button_enable", {})
            fcb_raw = fcb.get("configs", [{}])[0].get("value", "false").lower()
            fcb_bool = fcb_raw == "true"
            mqtt.publish_sensor("Fast Charging Button Enabled", "fast_charging_button_enabled", "",
                                "ON" if fcb_bool else "OFF")
            mqtt.client.publish("wallbox/fast_charging_button_enable/state",
                                "ON" if fcb_bool else "OFF", retain=True)

            max_avail = safe_get("configs/lmgmt/max_available_current", {})
            max_avail_raw = max_avail.get("configs", [{}])[0].get("value", "0")
            try:
                max_avail_a = round(int(max_avail_raw) / 1000, 1)
            except:
                max_avail_a = 0
            mqtt.publish_sensor("Max Available Current (LMGMT)", "lmgmt_max_available_current", "A", max_avail_a)

            if str(max_avail_raw) != str(last_sent_max_avail):
                mqtt.client.publish("wallbox/max_available_current/state", max_avail_raw, retain=True)
                last_sent_max_avail = max_avail_raw

            try:
                phases = box.get("maxPhases", 3)
                current_A = int(max_avail_raw) / 1000
                current_kW = round(current_A * 230 * phases / 1000, 2)
                mqtt.client.publish("wallbox/charging_power_kw/state", current_kW, retain=True)
            except:
                pass

            min_def = safe_get("configs/lmgmt/min_default_current", {})
            min_def_raw = min_def.get("configs", [{}])[0].get("value", "0")
            try:
                min_def_a = round(int(min_def_raw) / 1000, 1)
            except:
                min_def_a = 0
            mqtt.publish_sensor("Min Default Current (LMGMT)", "lmgmt_min_default_current", "A", min_def_a)
            mqtt.client.publish("wallbox/min_default_current/state", min_def_raw, retain=True)

            pv_delay = safe_get("configs/lmgmt/pv_delay", {})
            pv_delay_raw = pv_delay.get("configs", [{}])[0].get("value", "0")
            try:
                pv_delay_s = int(pv_delay_raw)
            except:
                pv_delay_s = 0
            mqtt.publish_sensor("PV Delay (LMGMT)", "lmgmt_pv_delay", "s", pv_delay_s)
            mqtt.client.publish("wallbox/pv_delay/state", pv_delay_raw, retain=True)

            pv_min_share = safe_get("configs/lmgmt/pv_min_share", {})
            pv_min_raw = pv_min_share.get("configs", [{}])[0].get("value", "0")
            try:
                pv_min_int = int(pv_min_raw)
            except:
                pv_min_int = 0
            mqtt.publish_sensor("PV Min Share (LMGMT)", "lmgmt_pv_min_share", "%", pv_min_int)
            mqtt.client.publish("wallbox/pv_min_share/state", pv_min_raw, retain=True)

            pv_enable = safe_get("configs/lmgmt/pv_enable", {})
            pv_raw = pv_enable.get("configs", [{}])[0].get("value", "false").lower()
            pv_bool = pv_raw == "true"
            mqtt.publish_sensor("PV Optimization Enabled", "lmgmt_pv_enable", "", "ON" if pv_bool else "OFF")
            mqtt.client.publish("wallbox/pv_enable/state", "ON" if pv_bool else "OFF", retain=True)

            cpe = safe_get("configs/lmgmt/connector_phase_enable", {})
            cpe_raw = cpe.get("configs", [{}])[0].get("value", "false")
            mqtt.publish_sensor("Connector Phase Enable", "connector_phase_enable", "", cpe_raw)

            cps = safe_get("configs/lmgmt/connector_phase_source", {})
            cps_raw = cps.get("configs", [{}])[0].get("value", "")
            mqtt.publish_sensor("Connector Phase Source", "connector_phase_source_read", "", cps_raw)
            mqtt.client.publish("wallbox/connector_phase_source/state", cps_raw, retain=True)

    except Exception as e:
        log_status(f"Error in main loop: {e}")

    loop_duration = time.time() - loop_start
    mqtt.publish_sensor("Wallbox Loop Duration", "loop_duration", "s", round(loop_duration, 2))
    mqtt.publish_sensor("Wallbox Heartbeat", "heartbeat", "", int(time.time()))

    time.sleep(cfg["poll_interval"])
