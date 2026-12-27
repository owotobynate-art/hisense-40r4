#!/usr/bin/env python3
"""Read-only UPnP descriptor probe (plain HTTP GETs, nothing sent but the
request line). The TV answered on TCP 38400; this finds what it serves.

Usage:  py diagnostics\\upnp_probe.py <tv-ip>
"""
import socket
import sys

PATHS = ["/", "/description.xml", "/rootDesc.xml", "/upnp/description.xml",
         "/dmr.xml", "/device.xml", "/MediaRenderer.xml", "/desc.xml"]


def get(ip, port, path):
    s = socket.create_connection((ip, port), timeout=4)
    s.sendall(f"GET {path} HTTP/1.0\r\nHost: {ip}\r\n\r\n".encode())
    chunks = []
    try:
        while True:
            data = s.recv(8192)
            if not data:
                break
            chunks.append(data)
            if sum(len(c) for c in chunks) > 200_000:
                break
    except socket.timeout:
        pass
    finally:
        s.close()
    return b"".join(chunks).decode(errors="replace")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    for path in PATHS:
        try:
            resp = get(ip, 38400, path)
        except OSError as e:
            print(f"{path}: error {e}")
            continue
        head, _, body = resp.partition("\r\n\r\n")
        status = head.splitlines()[0] if head else "(empty)"
        print(f"\n=== {path} -> {status} ({len(body)} bytes) ===")
        if "200" in status and body.strip():
            print(body[:3000])
