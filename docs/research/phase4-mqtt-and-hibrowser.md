# Phase 4 — MQTT bridge proven, HiBrowser findings (2026-12-27)

## MQTT: plain, static, no TLS, no PIN
- Broker on 36669 resets every TLS handshake (any cert incl. 2018
  RemoteNOW `remoteclientmobile`, any SNI/ciphers/SECLEVEL).
- **Plain MQTT CONNECT with static `hisenseservice`/`multimqttservice`
  is accepted (CONNACK rc=0).** Dynamic RemoteNOW credentials rejected.
- Identity: client_id `MAC$his$md5(PATTERN$MAC)[:6]_vidaacommon_001`
  (PATTERN=38D65DC30F45109A369A86FCE866A85B); descriptor `mac=` works.
- `data/applist` query replies with app list. Broadcast state on
  `/remoteapp/mobile/broadcast/ui_service/state`.
- **Launch proven end-to-end**: launcher tile → PC helper
  (`bridge/helper.py`, HTTP :8090) → MQTT
  `ui_service/{cid}/actions/launchapp`
  `{"appId","name","url","urlType":37,"storeType":0}` → Netflix opened.
- Plain-text sendkey payload (`KEY_HOME`) per RemoteNOW APK strings;
  key efficacy not separately confirmed.
- Security note: broker is unauthenticated beyond static creds on LAN;
  anyone on the network can control the TV. Keep LAN trusted.

## HiBrowser
- Not exposed in TV browser context (fingerprint `hibrowser: []`).
- **Exposed inside installed-app container**: `HiBrowser.System` and
  `HiBrowser.File` are objects (no enumerable props).
- `HiBrowser.System.startApp(x)` returns 0 but opens nothing for
  netflix/youtube/browser/media/amazon_ignition, plain or JSON, with
  or without `loadLibrary('libhspdk-jsx.so')`. Direct launch: dead end.
- `HiBrowser.File` unexplored (registry read/write route; writes need
  approval + rollback).

## Hosting decision
- Launcher page → GitHub Pages (token lacks Pages permission; owner
  enables manually). Helper must stay on LAN: PC now; spare phone
  (Termux) or Pi Zero 2 W later. 4G CPE router ruled out (locked FW).
- Launcher Back-key trap: test tile swallows Back; Home button exits.
  Launcher must handle Back → stock home.
