#!/usr/bin/env python3
"""Pair with the TV over RemoteNow MQTT using the 2018 RemoteNOW client
certificate extracted locally into bridge/certs/ (see extract_cert.py).
The vidaa-control library supplies the MQTT/pairing logic; its bundled
2024 certificate is rejected by this protocol-1 broker.

Requires:  py -m pip install vidaa-control cryptography
Usage:     py bridge\\pair.py <tv-ip>
"""
import glob
import logging
import os
import re
import sys
import urllib.request

logging.basicConfig(level=logging.DEBUG,
                    format="%(levelname)s %(name)s: %(message)s")
HERE = os.path.dirname(os.path.abspath(__file__))


def tv_mac(ip):
    url = f"http://{ip}:38400/MediaServer/rendererdevicedesc.xml"
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            text = r.read().decode(errors="replace")
        m = re.search(r"\bmac=([0-9a-fA-F]{12})", text)
        if m:
            h = m.group(1)
            return ":".join(h[i:i + 2] for i in range(0, 12, 2)).upper()
    except Exception as e:
        print(f"descriptor fetch failed: {e}")
    return None


def cert_pair():
    certs = sorted(glob.glob(os.path.join(HERE, "certs", "*.crt.pem")))
    for cert in certs:
        key = cert.replace(".crt.pem", ".key.pem")
        if os.path.exists(key):
            return cert, key
    return None, None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    cert, key = cert_pair()
    if not cert:
        sys.exit("No cert in bridge/certs — run bridge\\extract_cert.py "
                 "on the RemoteNOW APK first.")
    mac = tv_mac(ip)
    print(f"cert: {cert}\nTV MAC (descriptor): {mac}")

    from vidaa import VidaaTV
    from vidaa.protocol import AuthMethod

    attempts = [
        ("static legacy creds + 2018 cert",
         dict(use_dynamic_auth=False)),
        ("dynamic legacy + 2018 cert",
         dict(use_dynamic_auth=True, auth_method=AuthMethod.LEGACY)),
        ("dynamic middle + 2018 cert",
         dict(use_dynamic_auth=True, auth_method=AuthMethod.MIDDLE)),
    ]
    for label, kwargs in attempts:
        print(f"\n--- {label} ---")
        tv = VidaaTV(host=ip, mac_address=mac, brand="his",
                     use_ssl=False,
                     auto_detect_protocol=False, **kwargs)
        if not tv.connect(timeout=8):
            print(f"{label}: connect failed")
            continue
        print(f"{label}: CONNECTED")
        apps = tv.get_apps(timeout=5)
        print(f"get_apps (pre-pairing) -> {str(apps)[:800]}")
        if tv.is_authenticated():
            print("Already authenticated (saved token).")
        else:
            tv.start_pairing()
            pin = input("PIN on TV? Type it, or just press Enter to skip: "
                        ).strip()
            if pin:
                ok = tv.authenticate(pin)
                print(f"authenticate -> {ok}")
                if not ok:
                    tv.disconnect()
                    continue
            else:
                print("Skipped PIN (legacy broker may not need pairing).")
        apps = tv.get_apps(timeout=5)
        print(f"get_apps -> {str(apps)[:800]}")
        tv.disconnect()
        print("\nPairing works:", label)
        print("Next: py bridge\\launch.py", ip, "netflix")
        return
    print("\nAll attempts failed. Paste the whole output to Muse.")


if __name__ == "__main__":
    main()
