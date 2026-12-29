---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-zero-press-pipeline-proof.md
---

# Zero-press remote pipeline PROVEN through install; launch gap isolated (2026-12-29T21:05Z)

Operator directive: "pushing the X button is archaic — the controller is just a device; fix remote access." Result: measured end-to-end on live console 192.168.1.177.

## Proven today with ZERO TV presses
1. **Push** — `[MKWV00026] MKW LANCR6.pkg` (sha `2bd22e01…bdde433`) FTP → `/data/pkg/`, RETR match.
2. **Install** — PS4-MCP `ps4_install_pkg` payload (raw ET_EXEC ELF → :9090; hijacks ScePartyDaemon pid 66, BGFT task 0x69 tx 6,619,136 B, `prepromote ready`, `AppInstallApp`, `register rv=0`) → `/user/app/MKWV00026/` appeared ~30 s, app.db registered (`#_promote_time` set). No FPKG i+, no button.
3. **State read** — DDP SRCH UDP 987 (1987 is registration port), zero-auth, stdlib client (`ATHENA:cache/scratch/ddp_query.py`); klog :3232; receipts via FTP.
4. **Launch mechanics live** — `ps4_launch_app` executes (payload log grows): running target → `0x8094000C` ALREADY_RUNNING; installed-not-running while a BIG APP holds foreground → `0x80940010` checkExistingApp (switch-branch one-shot payloads can't drive). MKWV00026 never crashed → cleanly refused, never executed.

## Closure sequence (authorized, in flight)
`ps4_kill_app MKWV00025` → foreground to XMB → `ps4_launch_app MKWV00026` (expect rv=0 spawn) → receipt/crash capture decides REA unk_819566e8: system_exec SELF either binds libSceLncUtil NIDs (executes) or repeats v22b INT-0x44 trap (dl-area is signature-gated).

## Facts
- ps4debug-NG NOT resident (:9021 closed) and NOT needed — PS4-MCP payload self-escalates (jbc) + BGFT.
- Nothing jailbreak-related survives reboot; persistence cost = the one boot-time exploit run already done today (uptime 5.4 h at test). `/data/*` persists; `/user/temp/payload.*` transient.
- Pipeline + rc semantics saved as skill `ps4-goldhen-ops/references/zero-press-payload-pipeline-2026-12-29.md`.
- Dead ends confirmed: webMAN (PS3-only), Second Screen RUO 997 closed, FPKG i+ has no HTTP/queue install (config `installAfter:false`, daemon FKP00002 downloads only).
