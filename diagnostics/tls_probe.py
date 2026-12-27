#!/usr/bin/env python3
"""TLS handshake variants against the TV MQTT broker (36669).

The broker kills modern handshakes. transport_protocol=1 is ancient;
try TLS 1.2-only, legacy ciphers, and with/without the client cert
bundled in the vidaa-control package.

Usage:  py diagnostics\\tls_probe.py <tv-ip>
"""
import os
import socket
import ssl
import sys


def cert_paths():
    try:
        import vidaa
        d = os.path.join(os.path.dirname(vidaa.__file__), "certs")
        return (os.path.join(d, "vidaa_client.pem"),
                os.path.join(d, "vidaa_client.key"))
    except Exception:
        return None, None


def attempt(ip, label, ctx):
    try:
        raw = socket.create_connection((ip, 36669), timeout=6)
        tls = ctx.wrap_socket(raw, server_hostname=ip)
        print(f"{label}: HANDSHAKE OK  version={tls.version()} "
              f"cipher={tls.cipher()}")
        tls.close()
        return True
    except Exception as e:
        print(f"{label}: {type(e).__name__}: {e}")
        return False


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    cert, key = cert_paths()
    print("client cert:", cert if cert and os.path.exists(cert) else "NOT FOUND")

    def base(with_cert=True):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        if with_cert and cert and os.path.exists(cert):
            ctx.load_cert_chain(cert, key)
        return ctx

    attempt(ip, "default+cert", base())
    attempt(ip, "default no cert", base(False))

    ctx = base(); ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    attempt(ip, "TLS1.2 only+cert", ctx)

    ctx = base(); ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    ctx.minimum_version = ssl.TLSVersion.TLSv1
    ctx.set_ciphers("ALL:@SECLEVEL=0")
    attempt(ip, "TLS1.0-1.2 ALL ciphers+cert", ctx)

    ctx = base(False); ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    ctx.minimum_version = ssl.TLSVersion.TLSv1
    ctx.set_ciphers("ALL:@SECLEVEL=0")
    attempt(ip, "TLS1.0-1.2 ALL ciphers no cert", ctx)

    for cipher in ("AES128-SHA", "AES256-SHA", "DES-CBC3-SHA",
                   "ECDHE-RSA-AES128-SHA", "AES128-SHA256"):
        ctx = base(); ctx.maximum_version = ssl.TLSVersion.TLSv1_2
        ctx.minimum_version = ssl.TLSVersion.TLSv1
        try:
            ctx.set_ciphers(cipher + ":@SECLEVEL=0")
        except ssl.SSLError as e:
            print(f"cipher {cipher}: unavailable locally ({e})")
            continue
        attempt(ip, f"cipher {cipher}+cert", ctx)


if __name__ == "__main__":
    main()
