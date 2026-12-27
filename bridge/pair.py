#!/usr/bin/env python3
"""Pair with the TV over RemoteNow MQTT using the vidaa-control library
(bundles the client certificate; we do not redistribute one).

Tries each auth generation (legacy / middle / modern) until one connects,
then starts PIN pairing. Requires:  py -m pip install vidaa-control

Usage:  py bridge\\pair.py <tv-ip>
"""
import logging
import sys
import urllib.request

logging.basicConfig(level=logging.DEBUG,
                    format="%(levelname)s %(name)s: %(message)s")


def descriptor(ip):
    url = f"http://{ip}:38400/MediaServer/rendererdevicedesc.xml"
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            text = r.read().decode(errors="replace")
        print(f"=== {url} ({len(text)} bytes) ===")
        print(text[:2500])
    except Exception as e:
        print(f"descriptor fetch failed: {e}")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    descriptor(ip)

    from vidaa import VidaaTV
    from vidaa.protocol import AuthMethod
    from vidaa.wol import get_mac_from_ip

    mac = get_mac_from_ip(ip)
    print(f"\nTV MAC from ARP: {mac}")

    for method in (AuthMethod.LEGACY, AuthMethod.MIDDLE, AuthMethod.MODERN):
        print(f"\n--- trying {method.value} auth ---")
        tv = VidaaTV(host=ip, mac_address=mac, use_dynamic_auth=True,
                     auth_method=method, brand="his",
                     auto_detect_protocol=False)
        if not tv.connect(timeout=8):
            print(f"{method.value}: connect failed")
            continue
        print(f"{method.value}: CONNECTED. Starting pairing...")
        if tv.is_authenticated():
            print("Already authenticated (saved token).")
        else:
            tv.start_pairing()
            pin = input("Enter the PIN shown on the TV: ").strip()
            ok = tv.authenticate(pin)
            print(f"authenticate -> {ok}")
            if not ok:
                tv.disconnect()
                continue
        apps = tv.get_apps(timeout=5)
        print(f"get_apps -> {str(apps)[:600]}")
        tv.disconnect()
        print("\nPairing works with", method.value, "auth. "
              "Next: py bridge\\launch.py", ip, "netflix")
        return
    print("\nAll auth methods failed to connect. Paste this whole output "
          "to Muse (the DEBUG lines show where it dies).")


if __name__ == "__main__":
    main()
