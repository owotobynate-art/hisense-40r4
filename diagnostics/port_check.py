#!/usr/bin/env python3
"""Read-only TCP port check against the TV's LAN address.

Opens a bare TCP connection to each candidate port and closes it. Sends no
payload, no credentials, no pairing request. Run ONLY against your own TV.

Usage:  python3 port_check.py <tv-ip-address>
"""
import socket
import sys

# Ports documented across VIDAA generations / common TV services.
CANDIDATES = {
    80: "HTTP (web UI / UPnP descriptor on some models)",
    443: "HTTPS",
    36669: "VIDAA RemoteNow MQTT over TLS (mobile remote app)",
    38400: "UPnP descriptor (some VIDAA models)",
    18400: "UPnP descriptor (some VIDAA models)",
    8008: "cast-style HTTP (not expected on VIDAA; control check)",
    8009: "cast-style TLS (not expected on VIDAA; control check)",
    5555: "ADB (not expected on VIDAA; control check)",
    22: "SSH (only if a previous mod left one; control check)",
    23: "Telnet (control check)",
}


def check(ip: str, port: int, timeout: float = 2.0) -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((ip, port))
        return "OPEN"
    except ConnectionRefusedError:
        return "closed (refused)"
    except (socket.timeout, TimeoutError):
        return "no answer (filtered/off)"
    except OSError as e:
        return f"error: {e}"
    finally:
        s.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    print(f"Checking {ip} (bare TCP connects only, nothing sent)...")
    for port, label in CANDIDATES.items():
        print(f"  {port:>5}  {check(ip, port):<24} {label}")
