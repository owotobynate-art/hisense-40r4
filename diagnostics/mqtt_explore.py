#!/usr/bin/env python3
"""Raw plain-MQTT exploration with proper RemoteNOW identity:
client_id = MAC$his$md5(PATTERN$MAC)[:6]_vidaacommon_001
dynamic username his$timestamp, salted md5 password.

Usage: py diagnostics\\mqtt_explore.py <tv-ip>
Watch TV for PIN / Home / Netflix.
"""
import hashlib
import json
import re
import sys
import time
import urllib.request

import paho.mqtt.client as mqtt

IP = sys.argv[1] if len(sys.argv) > 1 else "192.168.18.6"
PATTERN = "38D65DC30F45109A369A86FCE866A85B"


def tv_mac(ip):
    with urllib.request.urlopen(
            f"http://{ip}:38400/MediaServer/rendererdevicedesc.xml",
            timeout=5) as r:
        text = r.read().decode(errors="replace")
    h = re.search(r"\bmac=([0-9a-fA-F]{12})", text).group(1).upper()
    return ":".join(h[i:i + 2] for i in range(0, 12, 2))


MAC = tv_mac(IP)
CID = f"{MAC}$his${hashlib.md5(f'{PATTERN}${MAC}'.encode()).hexdigest()[:6]}_vidaacommon_001"
ts = int(time.time())
digit = sum(int(d) for d in str(ts)) % 10
salt_hash = hashlib.md5(f"his{digit}h*i&s%e!r^v0i1c9".encode()).hexdigest()[:6]
USERNAME = f"his${ts}"
PASSWORD = hashlib.md5(f"{ts}${salt_hash}".encode()).hexdigest().upper()
print(f"MAC={MAC}\nclient_id={CID}\nusername={USERNAME}")


def on_connect(c, u, flags, rc, props=None):
    print("connected rc=", rc)
    c.subscribe("#")


def on_message(c, u, msg):
    if "/tv/" in msg.topic:
        return  # our own echo
    print(f"  << {msg.topic}  {msg.payload[:400]!r}")


c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=CID)
c.username_pw_set("hisenseservice", "multimqttservice")
c.on_connect = on_connect
c.on_message = on_message
c.connect(IP, 36669, 60)
c.loop_start()
time.sleep(2)

steps = [
    ("vidaa_app_connect",
     f"/remoteapp/tv/ui_service/{CID}/actions/vidaa_app_connect",
     json.dumps({"deviceType": "Android", "connectResult": 0})),
    ("HOME key",
     f"/remoteapp/tv/remote_service/{CID}/actions/sendkey",
     json.dumps({"keycode": "KEY_HOME"})),
    ("launch netflix",
     f"/remoteapp/tv/ui_service/{CID}/actions/launchapp",
     json.dumps({"appId": "netflix", "name": "Netflix", "url": "netflix"})),
    ("applist query",
     f"/remoteapp/tv/ui_service/{CID}/actions/vidaaapplist", ""),
]
for label, topic, payload in steps:
    print(f">> {label}")
    c.publish(topic, payload)
    time.sleep(5)

print("listening 10s more...")
time.sleep(10)
c.loop_stop()
print("done")
