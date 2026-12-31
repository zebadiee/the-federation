---
branch: 02-command
role: forensics-milestone
worm: false
status: final
date: '2026-12-31'
system: fed-0.1.0
---

# Rung-5 CP wedge root cause + flight-2 fix (boot53 v30 anomaly, Dec 31 02:07Z)

Full forensics: `ATLAS:~/mkw-flight-retr-20261231/FLIGHT-RETR-FINDINGS-20261231.md`
(+ MANIFEST.sha256; mirror ATHENA scratch `rung5b/`). Worker sa-0-3bed0cb7, console read-only throughout.

## Decisive negatives
- `/data/MKWPROBE/flight/**` absent, `radv-ps4.log` absent, `gpu-hang.txt` 0 B — **no IB dumps exist**.
- Flight recorder NEVER ran: `mkdir(/data/MKWPROBE/flight)` silently fails every flight; all ib/mem
  writes are fd-gated. Hypothesis (a) recorder-churn: DEAD.

## Named trigger (high conf)
Set-bound descriptor user-data push in fork `radv_cmd_buffer.c` (~L1908): one 32-bit dword per
64-bit pointer via `radeon_set_sh_reg_seq` (`5bSETVA reg=0xb038 val=0xfff88000`; hi logged
separately). gfx7 re-joins pointer from SGPR pair → lone low-half SSBO VA → bogus deref →
unrecoverable CP fault / ring wedge at first set-bound textured draw (`gna00 TEXSSBO first quad`,
submit 4). Signature identical in v28 (01:44Z) + v30 (02:07Z), same boot: `completed` frozen at 3
while submits 7→28 queue; **24 post-hang submits escalated ring hang → system loss**. Hypothesis
(b) GNM escalation WINS; (c) refuted (bit-identical deterministic hangs, boot51 clean, reboot post-dates).

## Flight-2 fix (staged by sa-0-e119d537; operator gate before launch)
1. CURE: emit 64-bit low+hi pointer pairs on set-bound path (`radeon_emit_32bit_pointer` semantics); belt: descriptor bufs in hi=0 window.
2. CONTAINMENT: after `ps4_report_hang` — no submits into dead ring; GNM ctx teardown.
3. EVIDENCE: log mkdir/open rc; flat-file fallback `/data/MKWPROBE/flight_progress.txt` + `ib-*.bin`; `O_SYNC`+`fsync` so CS survives power-cycles.
4. OPS: fresh boot before flight 2 (ring-hang damage per-boot).

## Timeline addendum (operator-confirmed)
v30 EXEC ~02:07Z → wedge ~02:14Z → Telegram alert → operator TV reboot. Dec 31 10:02Z extra system-crash
bundle `NPXS20998_1798711329` (orbiscore-systemcrash; follows operator manual payload re-injection from
laptop 192.168.1.162; XMB + MKW BOOT tiles verified back; MCP chain resident).
