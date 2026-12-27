#!/usr/bin/env python3
"""Launch a stock app / send a key via the paired MQTT bridge.

Usage:
  py bridge\\launch.py <tv-ip> netflix|youtube|amazon|...
  py bridge\\launch.py <tv-ip> key:KEY_HOME
"""
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ip, target = sys.argv[1], sys.argv[2]
    from vidaa import VidaaTV
    from vidaa.wol import get_mac_from_ip
    tv = VidaaTV(host=ip, mac_address=get_mac_from_ip(ip),
                 use_dynamic_auth=True, brand="his")
    if not tv.connect(timeout=8):
        sys.exit("connect failed (paired yet? run bridge\\pair.py)")
    if target.startswith("key:"):
        print("send_key ->", tv.send_key(target[4:]))
    else:
        print("launch_app ->", tv.launch_app(target))
    tv.disconnect()


if __name__ == "__main__":
    main()
