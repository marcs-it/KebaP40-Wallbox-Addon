#!/usr/bin/with-contenv bashio

MQTT_HOST=$(bashio::config 'mqtt_host')
MQTT_PORT=$(bashio::config 'mqtt_port')
MQTT_USER=$(bashio::config 'mqtt_username')
MQTT_PASS=$(bashio::config 'mqtt_password')

WALLBOX_IP=$(bashio::config 'wallbox_ip')
WALLBOX_ID=$(bashio::config 'wallbox_id')
WALLBOX_USER=$(bashio::config 'wallbox_username')
WALLBOX_PASS=$(bashio::config 'wallbox_password')

POLL_INTERVAL=$(bashio::config 'poll_interval')

export MQTT_HOST MQTT_PORT MQTT_USER MQTT_PASS
export WALLBOX_IP WALLBOX_ID WALLBOX_USER WALLBOX_PASS
export POLL_INTERVAL

python3 /app/main.py
