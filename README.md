# Hisense 40R4 custom smart-TV environment

Open-source project to build a custom, ad-free home-screen environment for one
specific television: **Hisense 40R4** (40", software `V0000.01.00A.N0524`),
which runs **VIDAA U** (Linux-based, HTML5 web apps — not Android).

## Ground rules

- Research and **read-only diagnostics first**. This is a real, in-use TV.
- Never flash firmware without exact model/board/panel compatibility.
- Never assume another Hisense model's exploit, firmware or app registry applies.
- Every write to the TV needs a known rollback and the owner's explicit approval.
- Stock VIDAA stays responsible for tuner, HDMI, licensed DRM apps and recovery;
  our environment layers on top (hosted web-app launcher + optional LAN bridge).

## Status

- **Phase 1 — research: done.** See `docs/research/phase1-report.md`.
  Headline: VIDAA U; exact generation/SoC/RAM/storage unconfirmed; no existing
  project (incl. alvidaa) lists 40R4/N0524 as tested; APK sideloading is not a
  thing on VIDAA; safest route is a hosted web-app launcher + LAN bridge;
  root is optional later research; custom firmware is not realistic.
- **Phase 2 — read-only identification: kit ready, awaiting TV test.**
  See `diagnostics/README.md`.

## Layout

- `docs/research/` — evidence, compatibility notes, tested/untested records
- `diagnostics/` — read-only fingerprint page + local collector + port check
- `launcher/` — the custom home screen (Phase 3, not started)
- `bridge/` — LAN companion service (Phase 3, not started)
- `results/` — diagnostic output from the actual TV (gitignored: may contain
  device identifiers)
