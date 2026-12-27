#!/usr/bin/env python3
"""Raw plain-MQTT exploration of the protocol-1 broker.
Subscribes to everything, tries the pairing handshake + a volume key,
and prints every message the TV sends back.

Usage: py diagnostics\\mqtt_explore.py <tv-ip>
Watch the TV: a PIN may appear; volume may change.
"""
import json
import sys
import time

import paho.mqtt.client as mqtt

IP = sys.argv[1] if len(sys.argv) > 1 else "192.168.18.6"
CID = "38D65DC30F45109A369A86FCE866A85B"  # documented RemoteNOW client id


def on_connect(c, u, flags, rc, props=None):
    print("connected rc=", rc)
    c.subscribe("#")
    c.subscribe("/remoteapp/mobile/#")


def on_message(c, u, msg):
    print(f"  << {msg.topic}  {msg.payload[:300]!r}")


c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=CID)
c.username_pw_set("hisenseservice", "multimqttservice")
c.on_connect = on_connect
c.on_message = on_message
c.connect(IP, 36669, 60)
c.loop_start()
time.sleep(2)

steps = [
    ("vidaa_app_connect (pairing)",
     f"/remoteapp/tv/ui_service/{CID}/actions/vidaa_app_connect",
     json.dumps({"deviceType": "Android", "connectResult": 0})),
    ("HOME key",
     f"/remoteapp/tv/remote_service/{CID}/actions/sendkey",
     json.dumps({"keycode": "KEY_HOME"})),
    ("get tv state",
     f"/remoteapp/tv/ui_service/{CID}/actions/gettvstate", ""),
    ("launch netflix (appId+name+url)",
     f"/remoteapp/tv/ui_service/{CID}/actions/launchapp",
     json.dumps({"appId": "netflix", "name": "Netflix",
                 "url": "netflix"})),
    ("get app list",
     f"/remoteapp/tv/ui_service/{CID}/data/getapplist", ""),
]
for label, topic, payload in steps:
    print(f">> {label}: {topic} {payload}")
    c.publish(topic, payload)
    time.sleep(4)

print("listening 10s more (watch TV for PIN)...")
time.sleep(10)
c.loop_stop()
print("done")
