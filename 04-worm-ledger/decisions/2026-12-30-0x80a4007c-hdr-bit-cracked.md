---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-30'
promoted-from: 02-command/output/2026-12-30-0x80a4007c-hdr-bit-cracked.md
---

# 0x80A4007C pre-launch gate CRACKED: param.sfo HDR bit (2026-12-30T01:10Z)

Extends `2026-12-30-game-blocker-matrix-mkw-boot.md`. Read-only forensics (worker deleg_97885d41; pulls in ATHENA scratch `gatedir/`, `appdb_diff.json`, `app3.db`). No writes, no launches performed.

## Root cause (~90%)
`ATTRIBUTE & 0x20000000` = param.sfo flag #30 "This Application Supports HDR" (psdevwiki; sfo tooling `:supports_HDR`), mirrored into app.db `tbl_appinfo`. Process-starter `CheckPrepareProcessLaunchPkgApp` → HDR_CALIBRATION refusal when flagged and no calibration state. 7/7 perfect separation:
- blocked: COD 0x20800002, DOOM 0x20000002, GT7 0x20800020 (bit SET)
- working: Crew2 0x00800042, SGU 0x00000002, GTA5 0x00000002, LBP3 0x00000006 (bit CLEAR)
Red herrings eliminated: SYSTEM_VER (all ≪ 14.00), CONTENT_ID region, app.pkg presence, app.json piece URLs (deleted ones launch fine), BGFT task registration (all present).
**DOOM anomaly resolved:** sfo cloned from retail `UP9000-CUSA36666_00-SCUS974900000001` → inherited HDR bit → false positive on a non-HDR port.

## Fix ladder
1. PREFERRED (one at-TV op, global, no reboot): run HDR calibration once (Settings → Sound and Screen → Video Output → HDR: Adjust HDR / or HDR=Off then calibrate path) → unblocks GT7+COD+DOOM together.
2. Backup (~60% first-try): FTP whole-file app.db replace with bit cleared per row (405 KB, no -wal/-shm) — requires ONE reboot + exploit re-run for lnc_service reload; re-registration restores bit from pkg sfo.
3. sfo-repatch repackage: sane only for DOOM (169 MB).

## Standing doctrine update
Any future title launch-blocked with 0x80A4007C: read ATTRIBUTE bit 0x20000000 from app.db first — zero forensics needed.
