import paho.mqtt.client as mqtt
import json

class MQTTPublisher:
    def __init__(self, cfg):
        self.cfg = cfg
        #self.client = mqtt.Client()
        self.client = mqtt.Client(client_id="keba_wallbox_addon")

        # Optional: Auth
        if cfg.get("mqtt_user"):
            self.client.username_pw_set(cfg["mqtt_user"], cfg["mqtt_pass"])

        # Callbacks
        self.phase_callback = None
        self.price_callback = None
        self.lmgmt_number_callback = None
        self.lmgmt_switch_callback = None
        self.kw_callback = None
        self.lmgmt_select_callback = None

        # Logging / Debug
        self.client.on_connect = lambda c, u, f, rc: print("MQTT connected:", rc)
        self.client.on_disconnect = lambda c, u, rc: print("MQTT disconnected:", rc)
        
        # Global dispatcher
        self.client.on_message = self._on_message

        # Connect
        self.client.connect(cfg["mqtt_host"], cfg["mqtt_port"], 60)
        self.client.loop_start()
        
        self.publish_status_sensor()

    # ---------------------------------------------------------
    # GLOBAL DISPATCHER
    # ---------------------------------------------------------
    def _on_message(self, client, userdata, msg):
        topic = msg.topic

        # Phase toggle
        if topic.startswith("wallbox/command/set_phases/"):
            if self.phase_callback:
                self.phase_callback(client, userdata, msg)
            return

        # Price setter
        if topic == "wallbox/command/set_price":
            if self.price_callback:
                self.price_callback(client, userdata, msg)
            return

        # kW setter
        if topic == "wallbox/lmgmt/set_number/charging_power_kw":
            if self.kw_callback:
                self.kw_callback(client, userdata, msg)
            return

        # LMGMT number
        if topic.startswith("wallbox/lmgmt/set_number/"):
            if self.lmgmt_number_callback:
                self.lmgmt_number_callback(client, userdata, msg)
            return

        # LMGMT switch
        if topic.startswith("wallbox/lmgmt/set_switch/"):
            if self.lmgmt_switch_callback:
                self.lmgmt_switch_callback(client, userdata, msg)
            return
        
        # LMGMT select
        if topic.startswith("wallbox/lmgmt/set_select/"):
            if self.lmgmt_select_callback:
                self.lmgmt_select_callback(client, userdata, msg)
            return

    # ---------------------------------------------------------
    # SUBSCRIBE METHODS
    # ---------------------------------------------------------
    def subscribe_phase_toggle(self, callback):
        self.phase_callback = callback
        self.client.subscribe("wallbox/command/set_phases/#")

    def subscribe_set_price(self, callback):
        self.price_callback = callback
        self.client.subscribe("wallbox/command/set_price")

    def subscribe_lmgmt_number(self, callback):
        self.lmgmt_number_callback = callback
        self.client.subscribe("wallbox/lmgmt/set_number/#")

    def subscribe_lmgmt_switch(self, callback):
        self.lmgmt_switch_callback = callback
        self.client.subscribe("wallbox/lmgmt/set_switch/#")

    def subscribe_kw(self, callback):
        self.kw_callback = callback
        self.client.subscribe("wallbox/lmgmt/set_number/charging_power_kw")

    def subscribe_lmgmt_select(self, callback):
        self.lmgmt_select_callback = callback
        self.client.subscribe("wallbox/lmgmt/set_select/#")

    # ---------------------------------------------------------
    # DISCOVERY PUBLISHERS
    # ---------------------------------------------------------
    def publish_sensor(self, name, unique_id, unit, value):
        config_topic = f"homeassistant/sensor/wallbox_{unique_id}/config"
        state_topic = f"wallbox/{unique_id}/state"

        config = {
            "name": name,
            "state_topic": state_topic,
            "unit_of_measurement": unit,
            "unique_id": f"wallbox_{unique_id}",
            "device": {
                "identifiers": ["wallbox_keba"],
                "name": "KEBA Wallbox",
                "manufacturer": "KEBA"
            }
        }

        # Energy dashboard compatibility
        if unit in ["W", "kW"]:
            config["device_class"] = "power"
            config["state_class"] = "measurement"

        if unit in ["kWh", "Wh"]:
            config["device_class"] = "energy"
            config["state_class"] = "total_increasing"

        self.client.publish(config_topic, json.dumps(config), retain=True)
        self.client.publish(state_topic, value, retain=True)

    def publish_button(self, name, unique_id, command_topic):
        config_topic = f"homeassistant/button/{unique_id}/config"

        config = {
            "name": name,
            "command_topic": command_topic,
            "unique_id": unique_id,
            "device": {
                "identifiers": ["wallbox_keba"],
                "name": "KEBA Wallbox",
                "manufacturer": "KEBA"
            }
        }

        self.client.publish(config_topic, json.dumps(config), retain=True)

    def publish_number(self, name, unique_id, command_topic, min_value, max_value, step, unit):
        config_topic = f"homeassistant/number/{unique_id}/config"
        state_topic = f"wallbox/{unique_id}/state"

        config = {
            "name": name,
            "command_topic": command_topic,
            "state_topic": state_topic,
            "unique_id": unique_id,
            "min": min_value,
            "max": max_value,
            "step": step,
            "unit_of_measurement": unit,
            "device": {
                "identifiers": ["wallbox_keba"],
                "name": "KEBA Wallbox",
                "manufacturer": "KEBA"
            }
        }

        self.client.publish(config_topic, json.dumps(config), retain=True)
        #self.client.publish(state_topic, "", retain=True)

    def publish_switch(self, name, unique_id, command_topic):
        config_topic = f"homeassistant/switch/{unique_id}/config"
        state_topic = f"wallbox/{unique_id}/state"

        config = {
            "name": name,
            "command_topic": command_topic,
            "state_topic": state_topic,
            "unique_id": unique_id,
            "device": {
                "identifiers": ["wallbox_keba"],
                "name": "KEBA Wallbox",
                "manufacturer": "KEBA"
            }
        }

        self.client.publish(config_topic, json.dumps(config), retain=True)
        self.client.publish(state_topic, "OFF", retain=True)
        
    def publish_select(self, name, unique_id, command_topic, options):
        config_topic = f"homeassistant/select/{unique_id}/config"
        state_topic = f"wallbox/{unique_id}/state"
    
        config = {
            "name": name,
            "command_topic": command_topic,
            "state_topic": state_topic,
            "options": options,
            "unique_id": unique_id,
            "device": {
                "identifiers": ["wallbox_keba"],
                "name": "KEBA Wallbox",
                "manufacturer": "KEBA"
            }
        }
    
        self.client.publish(config_topic, json.dumps(config), retain=True)
        self.client.publish(state_topic, "", retain=True)
    
    def publish_status(self, message):
        self.client.publish("wallbox/status", message, retain=True)
    def publish_status_sensor(self):
        config_topic = "homeassistant/sensor/wallbox_status/config"
        config = {
            "name": "Wallbox Status",
            "state_topic": "wallbox/status",
            "unique_id": "wallbox_status",
            "device": {
                "identifiers": ["wallbox_keba"],
                "name": "KEBA Wallbox",
                "manufacturer": "KEBA"
            }
        }
        self.client.publish(config_topic, json.dumps(config), retain=True)

    
