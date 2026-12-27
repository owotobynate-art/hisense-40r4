#!/usr/bin/env python3
"""Launch a stock app / send a key via the paired MQTT bridge
(2018 RemoteNOW cert in bridge/certs/).

Usage:
  py bridge\\launch.py <tv-ip> netflix|youtube|amazon|...
  py bridge\\launch.py <tv-ip> key:KEY_HOME
"""
import sys

from pair import cert_pair, tv_mac


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ip, target = sys.argv[1], sys.argv[2]
    cert, key = cert_pair()
    from vidaa import VidaaTV
    tv = VidaaTV(host=ip, mac_address=tv_mac(ip), brand="his",
                 certfile=cert, keyfile=key, use_dynamic_auth=True,
                 auto_detect_protocol=False)
    if not tv.connect(timeout=8):
        sys.exit("connect failed (paired yet? run bridge\\pair.py)")
    if target.startswith("key:"):
        print("send_key ->", tv.send_key(target[4:]))
    else:
        print("launch_app ->", tv.launch_app(target))
    tv.disconnect()


if __name__ == "__main__":
    main()
