# Phase 2 fingerprint #2 — safe getters, 27 Dec 2026

Source: `results/fingerprint-20261227-061710.json` (gitignored; summary here).

## Identity, from the TV itself
- `Hisense_GetModelName` = **`40E5600EX`** — the internal/platform model.
  The retail badge is 40R4. This is a close sibling of the alvidaa-documented
  `HE40E5600FFWTS` (rooted on `V0100.01.00A.N0410`, MT53xx/MT5863 class) —
  same 40E5600 family, different suffix/region/firmware. Still not a licence
  to run that model's root chain.
- `Hisense_GetFirmWareVersion` = `V0000.01.00A.N0524` (matches System Info).
- Brand `Hisense`, region **`EM`**, country code `ZZZ` (unset/generic),
  menu language `eng`, timezone `+1`.
- Capability code `2022090701`, feature code `861003009000003000000724`.
- 4K support: false. HDR support: false. (Consistent with 1080p SDR panel.)
- Public traces of 40E5600: a 2020-era 40" smart LED model sold in the
  Philippines; teardown photos show mainboard `RSAG7.820.8869` and Innolux
  `V400HJ6-PE1` panel on a 40E5600ES variant — useful for spare-board
  identification, not proof of this unit's board.

## Bridge behaviour learned
- `Hisense_getInstalledApps()` with no argument throws
  `TypeError: callback is not a function` → it is callback-style.
  Fingerprint v3 calls it with a callback (read-only listing).
- `Hisense_GetNetworkStatus()` throws
  `HiBrowser.System.getNetworkStatus is not a function` → wrapper exists,
  underlying implementation absent on this build. Do not rely on it.
- The `Hisense` object exposes no enumerable properties.

## Implication
Identity is now pinned: **40E5600EX / EM / V0000.01.00A.N0524**. Firmware,
recovery and compatibility searches should use 40E5600EX (and the 40E5600
family), not only the 40R4 retail name. Next: installed-apps list (v3),
port check (MQTT 36669?), `hisense://debug` existence, rear-label photo to
confirm suffix/serial/manufacture date.
