# Phase 2 fingerprint #1 — 27 Dec 2026 (owner's TV, N0524)

Source: `results/fingerprint-20261227-060850.json` (gitignored; summary here).

## Confirmed on the actual unit
- Platform: `Linux armv7l`, 4 CPU cores (`hardware_concurrency: 4`).
- UI viewport/screen reported to web apps: **1280×720** (720p UI scaled to the
  1080p panel), colour depth 24, devicePixelRatio 1.
  → Design the launcher at 1280×720 logical pixels.
- JS heap limit ≈ 286 MB. `fetch`, Promise, localStorage, IndexedDB,
  WebSocket, MediaSource all present.
- `canPlayType` says "probably" for H.264, HEVC, VP9 and AV1 (AV1 "probably"
  is suspicious on this class of hardware — treat codec answers as optimistic).
- No WebGL context (`webgl: null`) → no GPU string; launcher must not depend
  on WebGL. Canvas/CSS only.
- User agent is a spoofed legacy string (iPad / Safari 5.1 / WebKit 534.46);
  the engine is clearly newer than the UA claims. Do not feature-detect by UA.

## VIDAA bridge: present and powerful
64 `Hisense_*` names enumerated, including the ones that matter:
- `Hisense_installApp`, `Hisense_uninstallApp`, `Hisense_getInstalledApps`,
  `Hisense_StartApp` — web-app install/launch path exists on this build.
- Identity getters: `GetModelName`, `GetFirmWareVersion`, `GetBrand`,
  `GetRegion`, `GetCountryCode`, `GetCapabilityCode`, `GetFeatureCode`.
- File/dir functions: `CheckDir`, `CopyDir`, `DeleteDir`, `StartDir`,
  `SetFlagFile`, `WriteTvRunLog` — treat as dangerous; not to be called
  without a specific plan and rollback.
- No `HiUtils_*` names (that is the newer-generation bridge).
- Security note: any web page opened in this TV browser potentially gets
  this bridge. Do not browse untrusted sites on the TV.

## Still unknown
Exact model/region strings (safe getters added in fingerprint v2), SoC model,
RAM/storage, whether `hisense://debug` opens, MQTT port 36669, remote key
codes, rear-label details.
