---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-31'
promoted-from: 02-command (COS press addendum, operator-initiated flight 2)
---

# MKW Flight-2 press addendum — containment WINS, cure fails at same wall (MKWV00054, 2026-12-31 11:06Z)

## Press record (all agent-side, operator consent 'proceed' 10:39Z, autonomy disarmed same minute)
- Install via PS4-MCP `ps4_install_pkg`: BGFT task 000000e8, console app.pkg sha `a5fbf0fe…4118` = staged hash EXACT. Allowlist PINNED from console bytes (eboot `7b8c51bc…`); allowlist-check AUTHORIZED+ENABLED exit 0.
- Kill-first (pids 0x44/0x45) then `ps4_launch_app MKWV00054` → **rv=0x60000F0C = appId**, foreground oracle alive 24/24 polls.

## Verdict from harvested ladder (`atlas:~/mkw-flight2-20261231/harvest/ladder54_full_final.txt` sha `387832ee…cb07`, 23,142 B)
- CPU rungs landed one PAST boot53's last line: full gna00 chain, `tex DMA ACCEPTED`, `RUNGC_SSBO tri3`, `gna00 TEXSSBO first quad end_rc=0 submit_rc=0`.
- **Hang detector fired this boot** (identical signature: `hang? waiting 5, completed 3, submitted 28`) → **64-bit-ptr CURE did NOT clear the TEXSSBO quad wall.**
- **CONTAINMENT VICTORIOUS: submits 17–20 BLOCKED, later REFUSED → NO ring-hang escalation. Console NEVER lost, VSH healthy, app ran full loop `done n=237 dur_ms=62026 … END` and parked.** First-ever survivable GPU hang in this lane.

## Defects logged (fix before flight 3)
1. Recorder ladder filename not bumped per build (v31 truncated/rewrote `mkw_boot53.txt`, mdtm 11:06:35Z — flight looked silent).
2. Hang body writer emits 0 B (file truncated 11:05:29Z, body never written).
3. `flight/` subdir ib opens still ENOENT(2) despite flat-fallback patch — dump path unproven.
4. v31 never `build-register`ed → correlate lineage NO-BUILD-RECORD; classifier misfire: `END_with_hang_containment` outside closed receipt mapping → verdict EXEC_UNCONFIRMED (card delivered, provenance live).
5. My own COS 11:13Z live read was wrong on (a) and (b) — lesson: absence of expected filenames proves nothing until per-build naming is enforced.

## next_exact_step (build lane v32, zero console writes)
Bump ladder filename per build; make hang-body + ib writers actually land bytes (flat O_SYNC path, verify via sandbox pre-run); dump the EXACT user-data dword stream emitted at `TEXSSBO first quad` (5bSETVA seq at radv_cmd_buffer.c ~L1908) + compile/submit watchdog on that rung; build-register + vet ≥80% + pin next free tid; flight 3 DECODES the still-fatal submit instead of re-testing the wall.
