# Hisense 40R4 — Phase 1 Technical Research Report

**Target:** Hisense 40R4, 40-inch, software `V0000.01.00A.N0524`, extended version `N0524`, serial displayed as all zeros (owner-reported, 26 Dec 2026)
**Status:** Research only. Nothing has been run on, sent to, or changed on the television.
**Programming rule:** Owner instruction — use the ChatGPT API for programming tasks. No programming was done for this report. See §10 for a current blocker on that route.

---

## Executive summary

1. **This is almost certainly a VIDAA U television, not Android TV, Google TV or Roku TV.** Australian retail/specification listings for the exact model `40R4` state VIDAA U, quad-core processor, 1920×1080, 2× HDMI 1.4, 2× USB 2.0, Ethernet, 2.4 GHz Wi-Fi b/g/n, no Bluetooth, DVB-T/T2, DLNA and Anyview mirroring. One review database (CHOICE) lists "Android" for the same model; that conflicts with the model specification sheet, multiple retailers, and your firmware-version format, and should be treated as a database error unless your TV's own menus prove otherwise.
2. **The exact VIDAA generation, SoC, RAM, storage and GPU are not yet confirmed.** A Nigerian seller listing for a 40R4 claims "VIDAA U2.5, 2019/2020, MediaTek" — plausible for a 2019 Series 4 set (the 49R4 sibling is listed as 2019, VIDAA U; the 40S4 successor in 2020 is listed as VIDAA 2.5), but a seller listing is not proof for your unit/region.
3. **Your firmware string matters more than the model name.** `V0000.01.00A.N0524` belongs to an older VIDAA branch (`01.00A`) than the `06.xx` / `09.xx` builds most current VIDAA research targets. The closest documented relative found is a 40-inch `HE40E5600FFWTS` on `V0100.01.00A.N0410`, for which root was achieved — on that exact model/firmware only.
4. **No existing project lists the 40R4 or N0524 as tested.** alvidaa's tested-models matrix (52 builds) contains no 40R4 and no N0524. Its root chains are explicitly model- and firmware-specific. Do not run any of them on your TV.
5. **The realistic route is a hybrid, no-root-first environment:** a custom HTML5 launcher/web-app environment installed as a VIDAA web app (if the legacy installer/bridge is present on your build), plus a small always-on LAN bridge for remote/app-launch control, keeping stock VIDAA for tuner, licensed streaming DRM, settings and recovery. Root is a later, optional research track. Custom firmware is not a realistic or safe goal for this set.
6. **Android APK sideloading is not possible on VIDAA.** VIDAA is Linux-based; its apps are principally HTML5 web apps (name + URL) plus vendor native apps. "Sideloading" here means installing custom web apps/tiles, not APKs.

---

## 1. What operating system does it actually run?

**Confirmed to a high standard (model level): VIDAA U.**
- Appliances Online (AU) 40R4 listing: "Operating System: VIDAA U, Processor: Quad Core", 1080p, HDMI 1.4 ×2, USB 2.0 ×2, Ethernet/Wi-Fi, Freeview+, Netflix, Stan.
  https://www.appliancesonline.com.au/product/hisense-40-inch-series-4-full-hd-smart-led-tv-40r4
- 40R4 specification sheet (PDF): 1920×1080, direct LED, HEVC, quad-core, HDMI 1.4/HDCP 1.4, USB 2.0 ×2, Ethernet, Wi-Fi b/g/n 2.4 GHz, Bluetooth: No, DVB-T/T2, DLNA, Anyview, remote EN2B27.
  https://cdn.appliancesonline.com.au/ak/6/f/7/c/6f7c0d4aa0f43954b3b56f67c356fa8d5a4d1304_40R4_Specifications_Sheet.pdf
- Sibling/successor context: 49R4 listed as Year 2019, VIDAA U; 40S4 described by the retailer as "the updated 2020 model that has superseded the 40R4 2019 model", VIDAA 2.5.
- Hisense UK support describes exactly your version-display format for VIDAA sets: e.g. "V0000.01.00a I0511, Extended Version I0511" under Support → System Info → Version.
  https://uk.hisense.com/support-faqs-tv

**Conflicting claim, discounted:** CHOICE lists the 40R4 operating system as "Android". No Android build fingerprint, Play Store, ADB or Android version is associated with the model anywhere else, and your `V0000.01.00A.N0524` string is the VIDAA format above. Verify on your set anyway in Phase 2 (boot logo, home screen, Settings → Support → System Info).

**VIDAA generation — unconfirmed.** Candidates in order of plausibility:
- VIDAA U2.5-era (2019/2020) — seller claim for 40R4; successor 40S4 is VIDAA 2.5.
- An older U2/U3-era branch kept alive by later maintenance builds — the `01.00A` branch and the `N0524` extended code suggest the *build* is much newer than the *platform*. In Hisense extended-version codes the letter encodes the build year and the digits month/day (documented in owner forums for earlier letters); do not rely on a decoded date for N0524 until corroborated, but do not assume N0524 is a 2019 build either.

**Architecture of VIDAA (platform level, documented):** Linux-based; OS/driver/middleware layers under a web-app framework and launcher; HTML5 apps with a proprietary `Hisense_*` JavaScript system API; media via HLS/DASH/MSS with DRM manager. Source: VIDAA Web App Development Technical Guide (leaked/confidential-marked copy on Scribd — treat as reference, do not redistribute).
https://www.scribd.com/document/825727528/WebApp-Development-Guide-for-VIDAA

## 2. What hardware platform does it use?

| Item | Status |
|---|---|
| Panel | 40" (100 cm), 1920×1080, direct LED, 50 Hz, 8-bit — confirmed by spec sheet |
| CPU | "Quad Core" only — vendor/model **unknown** |
| SoC candidates | MediaTek family is most plausible: (a) MSD6886 — VIDAA guide lists MSD6886 AU 2019–2020 (Odin/Chromium 57) and EU 2019 (Chromium 47) / EU 2020 (Chromium 77); (b) MT53xx/MT5863 class — the documented SoC for the closest firmware relative HE40E5600FFWTS `01.00A.N0410` (ARMv7 Cortex-A53, Linux 3.18.25). Novatek is possible in later Hisense lines but unsupported for this model. **None is confirmed for 40R4.** |
| RAM / storage / GPU | **Unknown.** No credible source publishes them for 40R4. Do not design against guessed figures; Phase 2 fingerprinting (browser UA, `Hisense_*` getters, WebGL renderer string) may narrow the platform. |
| Connectivity | Ethernet, Wi-Fi 2.4 GHz b/g/n, no Bluetooth, HDMI 1.4 ×2 (ARC/CEC), USB 2.0 ×2, optical out — spec sheet |
| Remote | IR, EN2B27 — spec sheet |
| Bootloader / kernel | Unknown for this unit. The HE40 relative uses U-Boot → Linux 3.18.25, squashfs read-only root/`/3rd`, writable `/3rd_rw`, `/data`, `/perm`, SysV init, no package manager. That is a hypothesis to test, not a fact about your TV. |
| Serial all zeros | Unexplained. Possibilities include a replaced mainboard, factory/service state, or unprovisioned NVRAM. It matters: Hisense firmware portals key downloads to serial, and some VIDAA functions key identity to device ID/MAC. Record the rear-label model/serial/manufacture date and MAC addresses in Phase 2; do not publish them. |

## 3. Existing open-source projects — and their actual compatibility

| Project | What it does | Compatibility with 40R4 / N0524 |
|---|---|---|
| **alvidaa** (carteakey/alvidaa, MIT) https://github.com/carteakey/alvidaa | No-root LAN-bridge launcher (Lane 1), rooted DirectFB C++ launcher (Lane 4), root research for 2024+ VIDAA (MediaTek/Novatek) plus older-model guides; read-only `fingerprint-full.html` | **Not tested on 40R4/N0524.** Tested matrix has no 40R4. Root is explicitly model+firmware-specific. Its read-only fingerprint page and Lane-1 architecture are reusable *ideas/code to adapt*, after checking legacy MQTT auth. |
| **HE40E5600FFWTS guide** (inside alvidaa) https://carteakey.github.io/alvidaa/docs/models/HE40E5600FFWTS/V0100.01.00A.N0410/index.html | Root+SSH on `V0100.01.00A.N0410`, MT53xx/MT5863, browser-as-root, USB-symlink file-API bypass, shadow library, HamService persistence | Closest relative by firmware branch (`01.00A.Nxxxx`, 40"). **Applies only to that model/firmware** by its own statement. Valuable as a map of what to *look for* read-only; dangerous to run as-is. |
| **Bananamafia hisensehax** https://bananamafia.dev/post/hisensehax/ | 2021 research: `hisense://debug` installer, `Hisense_*` API, `File.read/write`, silent HTML5 app install; no root | Era-appropriate for a 2019 VIDAA U set. Whether `hisense://debug` survives in N0524 is a Phase-2 yes/no test (opening it installs nothing). |
| **trialuser/vidaa-appstore** https://github.com/trialuser/vidaa-appstore | Local HTTP+DNS server impersonating `vidaahub.com` to call `Hisense_installApp()` | Mechanism documented for newer VIDAA where install is gated to the vidaahub.com origin. Untested on 01.00A/N0524. |
| **weinzii/vidaa-edge** https://github.com/weinzii/vidaa-edge | PWA installer via DNS redirect + `Hisense_installApp` or direct `Appinfo.json` write via `HiUtils_createRequest` | Untested on this build; useful API reference. |
| **ztomer/hisense_vidaa**, **aura-tv**, **stevene1919/vidaa** (Home Assistant), **sehaas/ha_hisense_tv** | Web-app tile install, launchers, MQTT RemoteNow control (TLS 36669) across auth generations incl. legacy static auth for pre-2022 sets | Control-plane references. Legacy (pre-2022 / U2–U3) MQTT auth differs from 2024+ cert-gated auth; your build's generation must be probed, not assumed. |
| **epk2extract / pkg2extract** https://github.com/p0i5k/pkg2extract | Extracts MediaTek/Hisense `.pkg` firmware containers (AES/RSA; keys may be needed) | Only useful if we obtain the *exact* official 40R4 firmware file for offline analysis. No such file was found publicly for 40R4; third-party firmware sites were not trusted. |

No project found provides: a 40R4 device tree, a custom ROM/firmware for 40R4, a verified 40R4 root, or a verified 40R4 launcher install.

## 4. Is application sideloading possible?

- **APK/Android apps: no.** VIDAA is not Android; no ADB, no developer mode in the Android sense.
- **Custom HTML5 web apps/tiles: plausibly yes, unproven on N0524.** Three documented mechanisms, in increasing invasiveness:
  1. `hisense://debug` in the TV browser — legacy installer (name + URL + icons), present on pre-2022-era VIDAA, removed/gated on newer firmware. Your old branch makes this the single most promising first test.
  2. `Hisense_installApp()` from a page the TV trusts — on newer builds gated to `vidaahub.com` origin, hence DNS-redirect projects.
  3. Direct write of the app registry (`websdk/Appinfo.json` or `launcher/Appinfo.json`, path varies by generation) via the browser file bridge — a write operation; only after read-only recon and with a backup/rollback plan.
- Installed web apps are essentially a name, icons and a URL loaded in a container with the `Hisense_*` bridge injected. Locally hosted apps therefore need a host on your LAN (or a public HTTPS URL); the TV does not store a full app package.

## 5. Can we replace or customise the home screen?

- **Stock customisation:** VIDAA U allows relocating favourite apps on its ribbon; that is the supported ceiling.
- **True default-launcher replacement:** no documented VIDAA setting. Without root, the ceiling is (a) our launcher installed as a web-app tile, and/or (b) a LAN bridge that watches for the stock Home screen and relaunches ours (alvidaa Lane 1 pattern; stock Home may flash briefly on boot/wake).
- **With root (if ever achieved on this exact build):** a native launcher/supervisor in writable storage, bind-mounted UI changes, telemetry blocking — all model-specific work.
- Your design goals (tiles, categories, favourites, search, web apps, backgrounds, no ads) are achievable in the web-app launcher itself; the constraint is launch integration and performance on an old browser engine (possibly Chromium 47–59 class — design for that, not for a modern browser).

## 6. Is root technically achievable?

**Plausible, not established, and not the first move.**
- For: old VIDAA branch; documented browser privilege flaws in this era; a same-branch 40" relative (`01.00A.N0410`) rooted without flashing, with the browser running as uid 0 on that build; service-menu/UART traditions on Hisense/MediaTek sets.
- Against: no 40R4/N0524 report; N0524 may patch the N0410-era holes; every published chain warns it does not transfer across model/firmware; a failed persistence hook can boot-loop the UI; recovery without the exact official firmware file is weak.
- Custom firmware/replacement OS: **not realistic.** Signed/encrypted update packages, likely secure boot, no source, no device tree, no recovery image, serial-number problem. Even rooted VIDAA projects keep verified boot and stock partitions intact and modify only writable areas. We should adopt the same rule.

## 7. Can we build a custom environment without replacing firmware?

Yes — this is the recommended architecture:

```
[Hisense remote] → stock VIDAA (tuner, HDMI, DRM apps, settings, recovery)
                         ↑ launch / keys (MQTT RemoteNow, if supported on this build)
[Always-on LAN host: PC / Pi / NAS]
   ├─ serves our launcher + web apps (HTTP on LAN)
   ├─ bridge: app-launch, input switching, watcher (optional)
   └─ config, favourites, backgrounds, local-media index
[TV browser / installed web-app tile] → our home screen (HTML5, remote-first, 1080p)
```

Benefits: reversible (delete tile / stop host), stock streaming DRM untouched, no partition writes, works even if root never happens. Costs: host must stay awake for full function; Home-button behaviour depends on bridge/watcher support on this firmware; browser-engine age limits UI effects.

## 8. Tools, software and possible hardware

**Now (Phase 2, read-only):** a computer on the same LAN as the TV (your Dell Precision is enough), Git, Python 3, a browser; TV connected by Ethernet if possible; phone/camera for rear label and System Info screens; a notebook record of exact menu wording. No purchases.
**Later, only if justified:** always-on host (Raspberry Pi/NAS/old PC) for the bridge; FAT32 USB stick (only for official firmware or approved tests); USB-to-TTL serial adapter (3.3 V) + opening the TV — last-resort hardware route, only with a written plan, photos, and recovery options; multimeter if UART pads must be identified.
**Software references:** alvidaa (fingerprint page, Lane 1), vidaa-edge / vidaa-appstore (install APIs), Home Assistant VIDAA integrations (MQTT generations), epk2extract (only with an exact official firmware file).

## 9. Safest realistic route + roadmap ranked by feasibility

1. **Phase 2 — Read-only identification (next).** Rear label; System Info; boot/home screenshots; browser user-agent + `Hisense_*` getter enumeration via a locally served fingerprint page (adapted, read-only, no file reads beyond documented getters, no writes, no pairing); LAN service discovery (which ports answer — e.g. MQTT 36669, UPnP — without authenticating or brute-forcing); check whether `hisense://debug` merely *opens*. Deliverable: device identity card; go/no-go for install mechanism.
2. **Phase 3a — Launcher as a hosted web app (no install).** Build the 1080p remote-first home screen, served from your PC, opened in the TV browser. Proves performance, key handling, design. Zero TV writes.
3. **Phase 3b — Install as a tile (first write, reversible).** Only via the mechanism Phase 2 proves present, one test app, with uninstall/rollback verified. Then custom web apps, favourites, categories, backgrounds, search.
4. **Phase 3c — LAN bridge.** RemoteNow/MQTT control appropriate to this firmware generation; watcher to present our launcher on Home/wake if the protocol allows; local-media and HDMI tiles.
5. **Phase 4 — Hardening.** Telemetry/ad-domain DNS blocking at router level (careful: blocking `vidaahub.com` conflicts with DNS-redirect install methods), OTA policy decision (an update may remove the install path — or fix security holes; decide deliberately), backup of config/app registry, recovery runbook.
6. **Phase 5 (optional research) — Root on this exact build.** Only with read-only evidence that a documented primitive exists on N0524, a rescue path, and your explicit approval per step. Native launcher only if root is stable.
7. **Not planned:** custom firmware, bootloader modification, flashing other models' firmware, opening the TV for UART unless every software route is exhausted and you approve it.

### Risks register (top items)
- Bricking/boot-loop from registry writes or persistence hooks → mitigate: read-only first, one change at a time, rollback, no partition writes.
- Security: the same browser bridge that enables sideloading has let arbitrary web pages install apps/read files on VIDAA sets → do not browse untrusted sites on the TV; keep it LAN-only where possible.
- OTA updates changing/patching behaviour → record version before/after; decide update policy explicitly.
- Region/model mismatch: "40R4" listings are AU/Nigeria; your unit's region/board may differ → rear label + fingerprint before any compatibility claim.
- All-zero serial → official firmware/recovery downloads may be blocked → ask Hisense support for the exact firmware file early, before we need it.

## 10. ChatGPT API for programming — current blocker

Per your instruction, programming tasks will go through the ChatGPT API route already connected here (AgentRouter). I checked it today before writing this report: the account currently lists **one model, `deepseek-v4.1-flash`; the ChatGPT model previously available (`gpt-6.2-sol`, via the Responses API) is not currently listed.** Model availability on that gateway changes over time.

No code was written for this phase, so nothing is blocked yet. Before Phase 2 tooling / Phase 3 launcher code, choose one:
- **A.** Retry AgentRouter later and only code when a ChatGPT model is back;
- **B.** Connect a direct OpenAI API key through the secure entry flow (never paste it in chat) for programming tasks;
- **C.** Authorise a named substitute model for coding until ChatGPT returns.

Also note the standing caution for that gateway: prompts pass through a third-party router, so no private/confidential material goes through it; TV model/firmware and our own code are fine.

## 11. What I need from you for Phase 2

1. Photo of the rear label (model, serial, manufacture date, region) — for our records, not publication.
2. Photos/screenshots of: boot logo, home screen, Settings → Support → System Info (all fields), and the app list.
3. How the TV is networked (Ethernet/Wi-Fi), and whether a computer can be on the same LAN while you test.
4. Your choice on §10 (A/B/C) for when coding starts.
5. Confirmation that the TV browser may open a page served from your own computer on your LAN (read-only fingerprint), when we get there.

---

### Sources (accessed 26 Dec 2026)
- 40R4 listing/spec sheet (Appliances Online AU) — links in §1.
- Hisense UK support FAQ (version format) — https://uk.hisense.com/support-faqs-tv
- alvidaa repo + tested models + HE40 guide — https://github.com/carteakey/alvidaa ; https://carteakey.github.io/alvidaa/docs/models/HE40E5600FFWTS/V0100.01.00A.N0410/index.html
- Bananamafia hisensehax — https://bananamafia.dev/post/hisensehax/
- trialuser/vidaa-appstore — https://github.com/trialuser/vidaa-appstore
- weinzii/vidaa-edge — https://github.com/weinzii/vidaa-edge
- VIDAA Web App Development Guide (reference copy) — https://www.scribd.com/document/825727528/WebApp-Development-Guide-for-VIDAA
- CHOICE 40R4 (conflicting "Android" claim) — https://www.choice.com.au/products/electronics-and-technology/home-entertainment/tvs-and-projectors/hisense-40r4
