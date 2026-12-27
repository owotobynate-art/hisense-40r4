# Phase 3 milestone: custom tile install proven — 27 Dec 2026

## What happened
Owner pressed Install on `diagnostics/install-test-tile.html` (served from
his PC on the LAN). `Hisense_installApp` callback returned 0, the
"40R4 Test" tile appeared in Apps, and launching it opened the LAN page
full-screen. **Sideloading web apps on 40E5600EX / N0524 works without
root, DNS tricks, or the debug installer.** Remote keys in the app
container: arrows 37/38/39/40, digits standard.

## App registry (getInstalledApps, before test install)
14 preset apps. Their URL/StartCommand values are the launch commands our
launcher can pass to `Hisense_StartApp(cmd)` (to be verified per app):

| App | Command / URL |
|---|---|
| Netflix | `netflix` |
| Media | `media` |
| YouTube | `youtube` |
| Prime Video | `amazon_ignition` |
| AccuWeather | `accuweather` |
| TV Browser | `browser` |
| APPSTORE | https://appstore-vidaa.vidaahub.com/legacy/index-store.html |
| Game Center | http://apps.tvgam.es/... |
| Anyview Cast | `miracast` |
| TED | https://hisense.tvstore.opera.com:84/... |
| Toon Goggles | http://html5.toongoggles.com/ |
| YuppTV | http://www.yupptv.com/hisense/index.html |
| Kidoodle.TV | https://ctv-vewd.kidoodle.tv |
| Plex | http://plex.tv/web/tv/hisense?mixedContent=1 |

`getInstalledAppJsonObj()` reads `launcher/Appinfo.json` via
`HiBrowser.File.read(path, 1)`. (`getpresetedAppJsonObj` /
`writeInstallAppObjToJson` are not globals; likely closure-scoped.)

## System Info photo
Software/extended version confirmed as supplied; serial all zeros;
Ethernet + wireless MACs recorded privately by owner (not in repo).

## Implications
- Launcher = installed web app (LAN-hosted for now; public hosting such as
  GitHub Pages would remove the always-on-PC requirement — owner's choice).
- Tiles for stock apps via StartApp commands; web apps via URL.
- Tile URL embeds the PC's LAN IP: reserve it in the router (DHCP
  reservation) or the tile breaks when the IP changes.
- Uninstall path exists; test tile can be removed any time.
