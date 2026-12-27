# Phase 2 — read-only identification

Nothing here writes to the TV, installs anything, pairs anything, or changes
a setting. If any step shows something unexpected, stop and photograph it.

## Before you start
- TV and computer on the same LAN (Ethernet for the TV if you can).
- Photograph: rear label (model/serial/manufacture date), boot logo, home
  screen, Settings → Support → System Info (every field), app list.
- Note the TV's IP address (System Info / network settings) and whether it's
  on Ethernet or Wi-Fi. Keep label/serial photos private — don't post them.

## 1. Fingerprint page (browser + VIDAA bridge enumeration)
On the computer:
```
python3 diagnostics/serve.py
```
It prints a URL like `http://192.168.1.50:8080/`. Open that in the **TV's web
browser**. The page displays what it found and sends a copy back to your
computer (`results/fingerprint-<timestamp>.json`). Press a few remote keys
(arrows, OK, Back, Home, colour buttons) and photograph the key codes.
Then exit the browser normally.

What this tells us: browser engine/version (user agent), GPU/SoC hints
(WebGL renderer), screen/viewport, codec support, and which `Hisense_*` /
`HiUtils_*` bridge functions exist **by name** (none are called).

## 2. Port check (which services answer)
```
python3 diagnostics/port_check.py <tv-ip>
```
Bare TCP connects only — no payload, no login, no pairing. The key line is
36669 (RemoteNow MQTT): open = LAN bridge control is plausible.

## 3. Legacy installer existence check (look, don't touch)
In the TV browser address bar, type `hisense://debug` and press OK.
- If an installer page opens: photograph it, **install nothing**, press Back.
- If it errors/does nothing: photograph that too. Either answer is progress.

## Send back
The `results/fingerprint-*.json` file, the port-check output, and the photos.
Then we decide the Phase 3 install mechanism from evidence, not guesses.

> Windows note: use `py` (or `python`), not `python3` — `python3` is the Microsoft Store stub. Or double-click `run-diagnostics.bat` in the project root.
