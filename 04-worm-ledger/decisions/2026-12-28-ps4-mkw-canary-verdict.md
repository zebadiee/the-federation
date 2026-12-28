---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 03-operations/02-build/ps4-mkw-canary-verdict.md
---

# PS4 MKW pipeline verdict — the loader is clean, the payload was the problem

**Verdict (live-verified 2026-12-28 00:47–00:52Z):** the elfldr `:9021` spawn pipeline on PS4-177 (FW 14.00, GoldHEN) is **clean**. All prior "HTTP 200, zero output / no `canary.txt`" failures were **payload-side**: the OpenOrbis-built canary was emitting **Linux** syscall numbers on a **FreeBSD** kernel and silently executing garbage syscalls.

## Root cause — syscall ABI mismatch
| op | Linux (wrong) | FreeBSD/PS4 (correct) |
| :--- | :--- | :--- |
| write | 1 | **4** |
| open | 2 | **5** |
| close | 3 | **3** |
| exit | 60 | **1** |

Fix: hand-written `canary_fbsd.S` (`ATLAS:~/orbis-smoke/canary_fbsd.S`, 2026-12-28 00:47Z) with FreeBSD numbering → instant output on **both channels**.

## Receipts (re-probed live by COS at 00:52Z)
- **stdout channel:** `CANARY-OK` streamed in the HTTP response body of the `:9021` POST (pipe=1).
- **file channel:** FTP `192.168.1.177:2121 /data/MKWPROBE/canary.txt` → `CANARY-OK\n` (10 B, Dec 28) — child truly executed.
- **canary artifact:** `ATLAS:~/orbis-smoke/canary.bin` 87,680 B, sha256 `6bd3a057d517…f8302cb7`; FreeBSD asm variants `canary_fbsd.{S,o,bin}` alongside.
- **push harness:** `ATLAS:~/orbis-smoke/push_probe.py` (chunked send + socket-hold capture).
- **prior probe residue:** `/data/MKWPROBE/probe_out.txt` still shows only `PROBE-V2: enter (static Crema, VK_NO_PROTOTYPES)` (Dec 27) — the v2 probe payload predates the fix and carries the same Linux-syscall class of defect.

## Supersedes
- The 2026-12-28 00:35Z observation in capsule `CCv4-20261228T004230Z` — "socket held 30s (child alive) but no `/data/MKWPROBE/canary.txt`" — is now explained: **child was alive and fine**; payload syscalls were wrong. That capsule's "fix named spawn stage (qaflags/keep-trace)" branch is **downgraded**: the fresh-loader rebuild (worker `deleg_8a0f906a`) continues only as an sdk-nxg 14.00-offset refresh, not as a spawn-failure repair.
- Consistent with the payload-level posture in [[2026-12-27-federation-hardening-and-vision]] (no firmware change; payload rollback ladder) and the PS4 conduit rules in [[2026-12-26-federation-graph-twin-lanes]].

## Next exact step
Rebuild the real probe (`vk_icd_probe` chain) with FreeBSD-numbered syscalls (or a fixed crt), push the raw-ELF probe (`7f45 4c46` magic, e.g. `vk_icd_probe_v2.bin` 20,672,128 B) through `push_probe.py`, and read `/data/MKWPROBE/probe_out.txt` over FTP. Fallback lane unchanged: one Tier-1 reboot activates the hand-registered MKWV00004 tile.

## Guardrails in force
No `/system*` writes on console; app.db backups before any db write; firmware frozen at 14.00; reboot = Tier-1 operator sign-off; energy stack report-only.
