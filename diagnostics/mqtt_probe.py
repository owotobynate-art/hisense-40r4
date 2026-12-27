#!/usr/bin/env python3
"""Probe the TV's RemoteNow MQTT broker (TLS 36669): which auth generation?

Tries, in order, one bare MQTT CONNECT each (no publish, no pairing):
  1. legacy static credentials (pre-2022 VIDAA U2/U3)
  2. RemoteNOW dynamic (his$<timestamp> + salted md5)
  3. middle dynamic (XOR timestamp + standard salt)
  4. modern dynamic (XOR timestamp + modern salt)
Reports the CONNACK return code for each. Also fetches the UPnP
rendererdevicedesc.xml (transport_protocol) from port 38400.

Usage:  py diagnostics\\mqtt_probe.py <tv-ip>
"""
import hashlib
import socket
import ssl
import struct
import sys
import time
import uuid

PATTERN = "38D65DC30F45109A369A86FCE866A85B"
XOR = 6239759785777146216


def mqtt_connect_packet(client_id, username, password):
    def field(s):
        b = s.encode()
        return struct.pack(">H", len(b)) + b
    variable = field("MQTT") + bytes([4, 0xC2]) + struct.pack(">H", 60)
    payload = field(client_id) + field(username) + field(password)
    body = variable + payload
    # remaining length (assume < 16384)
    rl = b""
    n = len(body)
    while True:
        digit = n % 128
        n //= 128
        if n:
            digit |= 0x80
        rl += bytes([digit])
        if not n:
            break
    return b"\x10" + rl + body


def try_connect(ip, label, client_id, username, password):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        raw = socket.create_connection((ip, 36669), timeout=6)
        tls = ctx.wrap_socket(raw, server_hostname=ip)
    except Exception as e:
        print(f"{label}: TLS/connect failed: {e}")
        return
    try:
        tls.sendall(mqtt_connect_packet(client_id, username, password))
        tls.settimeout(6)
        data = tls.recv(64)
        if len(data) >= 4 and data[0] == 0x20:
            print(f"{label}: CONNACK rc={data[3]} "
                  f"({'ACCEPTED' if data[3] == 0 else 'refused'})")
        else:
            print(f"{label}: unexpected reply {data.hex() or '(empty/closed)'}")
    except Exception as e:
        print(f"{label}: error {e}")
    finally:
        try:
            tls.close()
        except Exception:
            pass


def dynamic(ip, label, xor, salt):
    mac = uuid.getnode()
    mac_str = ":".join(f"{(mac >> i) & 0xFF:02X}" for i in range(40, -1, -8))
    suffix = hashlib.md5(f"{PATTERN}${mac_str}".encode()).hexdigest()[:6]
    client_id = f"{mac_str}$his${suffix}_vidaacommon_001"
    ts = int(time.time())
    username = f"his${ts ^ XOR if xor else ts}"
    sum_digit = sum(int(d) for d in str(ts)) % 10
    inner = hashlib.md5(f"his{sum_digit}{salt}".encode()).hexdigest()[:6]
    password = hashlib.md5(f"{ts}${inner}".encode()).hexdigest().upper()
    try_connect(ip, label, client_id, username, password)


def descriptor(ip):
    for port in (38400, 18400):
        try:
            s = socket.create_connection((ip, port), timeout=4)
            s.sendall(f"GET /rendererdevicedesc.xml HTTP/1.0\r\n"
                      f"Host: {ip}\r\n\r\n".encode())
            data = b""
            s.settimeout(4)
            try:
                while True:
                    chunk = s.recv(8192)
                    if not chunk:
                        break
                    data += chunk
            except socket.timeout:
                pass
            s.close()
            text = data.decode(errors="replace")
            print(f"\n=== descriptor :{port} ({len(text)} bytes) ===")
            print(text[:2500])
        except OSError as e:
            print(f"descriptor :{port}: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    descriptor(ip)
    print()
    try_connect(ip, "legacy static", "hisense40r4_probe",
                "hisenseservice", "multimqttservice")
    dynamic(ip, "remotenow dynamic", False, "h*i&s%e!r^v0i1c9")
    dynamic(ip, "middle dynamic", True, "h*i&s%e!r^v0i1c9")
    dynamic(ip, "modern dynamic", True, "h!i@s#$v%i^d&a*a")
