#!/usr/bin/env python3
"""40R4 bridge helper: HTTP <-> plain MQTT to the TV.

Launcher page calls:
  GET /launch?app=netflix&name=Netflix
  GET /key?code=KEY_HOME
  GET /state            -> last broadcast state JSON
  GET /apps             -> TV app list JSON

Usage: py bridge\\helper.py <tv-ip> [port=8090]
Keep running while using the launcher. Ctrl+C to stop.
"""
import hashlib
import json
import re
import sys
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import paho.mqtt.client as mqtt

TV_IP = sys.argv[1] if len(sys.argv) > 1 else "192.168.18.6"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8090
PATTERN = "38D65DC30F45109A369A86FCE866A85B"

with urllib.request.urlopen(
        f"http://{TV_IP}:38400/MediaServer/rendererdevicedesc.xml",
        timeout=5) as r:
    desc = r.read().decode(errors="replace")
h = re.search(r"\bmac=([0-9a-fA-F]{12})", desc).group(1).upper()
MAC = ":".join(h[i:i + 2] for i in range(0, 12, 2))
CID = (f"{MAC}$his$"
       f"{hashlib.md5(f'{PATTERN}${MAC}'.encode()).hexdigest()[:6]}"
       "_vidaacommon_001")

state = {"last": None, "apps": None}
lock = threading.Lock()


def on_message(c, u, msg):
    with lock:
        if msg.topic.endswith("/data/applist"):
            state["apps"] = msg.payload.decode(errors="replace")
        elif "broadcast" in msg.topic:
            state["last"] = {"topic": msg.topic,
                             "payload": msg.payload.decode(errors="replace")}


mq = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=CID)
mq.username_pw_set("hisenseservice", "multimqttservice")
mq.on_message = on_message
mq.connect(TV_IP, 36669, 60)
mq.subscribe("#")
mq.loop_start()
mq.publish(f"/remoteapp/tv/ui_service/{CID}/data/applist", "")
print(f"MQTT connected to {TV_IP} as {CID}")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("[helper]", fmt % args)

    def _send(self, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/launch":
            app = q.get("app", [""])[0]
            name = q.get("name", [app])[0]
            payload = json.dumps({"appId": app, "name": name, "url": app,
                                  "urlType": 37, "storeType": 0})
            mq.publish(f"/remoteapp/tv/ui_service/{CID}/actions/launchapp",
                       payload)
            self._send(json.dumps({"ok": True, "launched": app}))
        elif u.path == "/key":
            code = q.get("code", [""])[0]
            mq.publish(f"/remoteapp/tv/remote_service/{CID}/actions/sendkey",
                       code)
            self._send(json.dumps({"ok": True, "key": code}))
        elif u.path == "/apps":
            mq.publish(f"/remoteapp/tv/ui_service/{CID}/data/applist", "")
            with lock:
                self._send(state["apps"] or "[]")
        elif u.path == "/ping.gif":
            gif = bytes.fromhex(
                "47494638396101000100800000000000ffffff21f9040100000000"
                "2c00000000010001000002024401003b")
            self._send(gif, "image/gif")
        elif u.path == "/state":
            with lock:
                self._send(json.dumps(state["last"]))
        else:
            self._send(json.dumps({"ok": True, "service": "40r4-helper"}))


print(f"Helper on http://0.0.0.0:{PORT}  (launcher calls /launch, /key)")
ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
