#!/usr/bin/with-contenv bashio

MQTT_HOST=$(bashio::config 'mqtt_host')
MQTT_PORT=$(bashio::config 'mqtt_port')
MQTT_USER=$(bashio::config 'mqtt_username')
MQTT_PASS=$(bashio::config 'mqtt_password')
WALLBOX_IP=$(bashio::config 'wallbox_ip')

export MQTT_HOST MQTT_PORT MQTT_USER MQTT_PASS WALLBOX_IP

python3 /app/main.py
