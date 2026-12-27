#!/usr/bin/env python3
"""Second-round broker probe: plain MQTT? SNI variants? What does the
server send before resetting?

Usage:  py diagnostics\\tls_probe2.py <tv-ip>
"""
import os
import socket
import ssl
import struct
import sys


def mqtt_connect(client_id="probe", user="hisenseservice",
                 pw="multimqttservice"):
    def field(s):
        b = s.encode()
        return struct.pack(">H", len(b)) + b
    body = (field("MQTT") + bytes([4, 0xC2]) + struct.pack(">H", 60)
            + field(client_id) + field(user) + field(pw))
    return b"\x10" + bytes([len(body)]) + body


def raw_exchange(ip, label, payload, use_tls=False, sni=None, with_cert=False):
    try:
        raw = socket.create_connection((ip, 36669), timeout=6)
        sock = raw
        if use_tls:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            ctx.maximum_version = ssl.TLSVersion.TLSv1_2
            if with_cert:
                import vidaa
                d = os.path.join(os.path.dirname(vidaa.__file__), "certs")
                ctx.load_cert_chain(os.path.join(d, "vidaa_client.pem"),
                                    os.path.join(d, "vidaa_client.key"))
            sock = ctx.wrap_socket(raw, server_hostname=sni)
            print(f"{label}: TLS OK {sock.version()} {sock.cipher()}")
        sock.settimeout(5)
        if payload:
            sock.sendall(payload)
        data = sock.recv(256)
        print(f"{label}: recv {data.hex() or '(empty)'}")
        sock.close()
    except Exception as e:
        print(f"{label}: {type(e).__name__}: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    # Does it speak plain MQTT without TLS?
    raw_exchange(ip, "plain MQTT CONNECT", mqtt_connect())
    # Does it send anything first (server banner)?
    raw_exchange(ip, "listen only", b"")
    # SNI variants
    for sni in (None, "hisense", "vidaa", "localhost", "mqtt"):
        raw_exchange(ip, f"TLS SNI={sni} +cert", mqtt_connect(),
                     use_tls=True, sni=sni, with_cert=True)
