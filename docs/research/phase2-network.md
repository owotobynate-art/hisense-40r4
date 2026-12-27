# Phase 2 network findings — 27 Dec 2026

TV at 192.168.18.6 on the owner's LAN (address may change; DHCP).

## Port check (bare TCP connects)
- **36669 OPEN** — VIDAA RemoteNow MQTT over TLS. The LAN bridge control
  channel exists on this build. Auth generation still to determine
  (legacy static vs PIN pairing vs cert-gated); do not pair/brute-force.
- **38400 OPEN** — UPnP descriptor service. `diagnostics/upnp_probe.py`
  fetches common descriptor paths read-only.
- Closed/filtered: 80, 443, 18400, 8008, 8009, 5555 (no ADB), 22, 23.

## hisense://debug
Typing `hisense://debug` in the TV browser went to a Google search instead
of opening an installer. Conclusion: the legacy debug installer is not
reachable that way on N0524 (removed, or the browser treats unknown schemes
as search). Install route therefore depends on `Hisense_installApp`
(origin restrictions unknown — see fingerprint v4 wrapper-source dump) or
the vidaahub.com DNS-redirect method.
