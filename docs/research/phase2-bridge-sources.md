# Phase 2 bridge wrapper sources — 27 Dec 2026

Dumped read-only via `String(window.Hisense_installApp)` etc. on the TV
(fingerprint v4). This is the actual code on 40E5600EX / N0524.

## Hisense_installApp(appId, appName, thumbnail, iconSmall, iconBig, appUrl, callback)
- **No origin/host check in the JS wrapper.** Unlike newer VIDAA builds
  (vidaahub.com-gated), nothing here verifies the calling page. Native side
  (`libhspdk-jsx.so`, loaded via `HiBrowser.loadLibrary`) could still check,
  but the documented gating on other models is in JS — absent here.
- 7 parameters (no storeType argument; `StoreType` is hardcoded `"foxxum"`).
- Builds a registry record:
  `{AppId, Thumb, Icon_96, Image, URL, AppName, Title, IconURL,
    StartCommand: appUrl, InstallTime, RunTimes: 0,
    StoreType: "foxxum", PreInstall: false}`
- Reads preset + installed registries (`getpresetedAppJsonObj()`,
  `getInstalledAppJsonObj()`), skips if the app already exists in either,
  appends to installed `AppInfo` array, persists via
  `writeInstallAppObjToJson(...)`, then `callback(0)` unconditionally
  (0 = success by convention; it does not verify the write).

## Hisense_uninstallApp(appId, callback)
- Removes matching `AppId` from installed registry and rewrites it.
  Registry file is **`launcher/Appinfo.json`** (written via
  `HiBrowser.File.write`). Note a bug: if the removed app was at index 0
  it writes an empty file instead of the remaining list — uninstall is
  safest when our test app is the only/first custom entry, and the
  registry can be rebuilt by reinstalling.
- `callback(0)` unconditionally.

## Hisense_getInstalledApps(callback)
- Callback signature is **`callback(err, jsonString)`** — v3 captured the
  first argument (null = no error), which is why it looked empty. The
  second argument is `{"AppInfo":[...]}` combining preset + installed apps.
  Log line: "getInstalledApps from 3rd_rw/appdata" → installed registry
  lives under `/3rd_rw/appdata` (writable partition, as on the HE40 sibling).

## Hisense_StartApp(cmd)
- Thin wrapper over `HiBrowser.System.startApp(cmd)` after loading
  `libhspdk-jsx.so`. `cmd` is presumably an app URL/StartCommand.

## UPnP 38400
Common descriptor paths all returned 404. Service exists; descriptor path
unknown. Not needed for the launcher route; parked.

## Conclusion
Phase 2 identification is complete enough to attempt the first reversible
write: install one harmless test tile (LAN-hosted page) via
`Hisense_installApp`, verify it appears/launches, then uninstall it via
`Hisense_uninstallApp`. Rollback = uninstall; worst case the registry file
is emptied and custom tiles (none yet) are lost. Stock/preset apps live in
a separate registry and are untouched by install.
