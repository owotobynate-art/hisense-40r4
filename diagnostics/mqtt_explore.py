#!/usr/bin/env python3
"""Try each descriptor MAC variant as MQTT identity (static creds,
plain MQTT). For each: vidaa_app_connect, HOME key, applist query.
Print any non-broadcast reply.

Usage: py diagnostics\\mqtt_explore.py <tv-ip>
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

with urllib.request.urlopen(
        f"http://{IP}:38400/MediaServer/rendererdevicedesc.xml",
        timeout=5) as r:
    desc = r.read().decode(errors="replace")
macs = {}
for field in ("mac", "macWifi", "macEthernet"):
    m = re.search(rf"\b{field}=([0-9a-fA-F:]{{12,17}})", desc)
    if m:
        h = m.group(1).replace(":", "").upper()
        macs[field] = ":".join(h[i:i + 2] for i in range(0, 12, 2))
print("descriptor MACs:", macs)


def trial(field, mac):
    cid = (f"{mac}$his$"
           f"{hashlib.md5(f'{PATTERN}${mac}'.encode()).hexdigest()[:6]}"
           "_vidaacommon_001")
    print(f"\n=== {field} {mac} cid={cid} ===")

    def on_message(c, u, msg):
        if "/tv/" in msg.topic or "broadcast" in msg.topic:
            return
        print(f"  << {msg.topic}  {msg.payload[:400]!r}")

    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid)
    c.username_pw_set("hisenseservice", "multimqttservice")
    c.on_message = on_message
    c.connect(IP, 36669, 60)
    c.loop_start()
    c.subscribe("#")
    time.sleep(1.5)
    for label, topic, payload in [
        ("authentication",
         f"/remoteapp/tv/ui_service/{cid}/actions/authentication", ""),
        ("HOME key plain",
         f"/remoteapp/tv/remote_service/{cid}/actions/sendkey",
         "KEY_HOME"),
        ("VOLUMEUP plain",
         f"/remoteapp/tv/remote_service/{cid}/actions/sendkey",
         "KEY_VOLUMEUP"),
        ("applist data",
         f"/remoteapp/tv/ui_service/{cid}/data/applist", ""),
        ("launch netflix json",
         f"/remoteapp/tv/ui_service/{cid}/actions/launchapp",
         json.dumps({"appId": "netflix", "name": "Netflix",
                     "url": "netflix", "urlType": 37, "storeType": 0})),
    ]:
        print(f">> {label}")
        c.publish(topic, payload)
        time.sleep(4)
    c.loop_stop()
    c.disconnect()


seen = set()
for field, mac in macs.items():
    if mac in seen:
        print(f"\n=== {field} same as earlier, skipping ===")
        continue
    seen.add(mac)
    trial(field, mac)
print("\ndone — did the TV react to any variant?")
