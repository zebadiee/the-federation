---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-30'
promoted-from: 02-command/output/2026-12-30-game-blocker-matrix-mkw-boot.md
---

# GAME-BLOCKER MATRIX + MKW boot-path proof (2026-12-30T01:00Z, zero presses)

Extends `2026-12-29-zero-press-game-launch-milestone.md`. Worker deleg_24978d1e; per-title logs `cache/scratch/logs/`, history snapshots `matrix_history_{before,after}.txt`.

## Matrix (kill-first → payload launch → sandbox/klog oracle)
| Title | rv | Verdict |
|---|---|---|
| The Crew 2 CUSA09665 | 0x60001B0C appId | EXECUTES, stable; emits NP-31730-4 nag only |
| Switch Galaxy Ultra CUSA00347 | 0x60001F0C | EXECUTES, stable |
| GTA V CUSA00411 | 0x6000240C | EXECUTES, stable (control) |
| LBP3 CUSA01077 | 0x6000300C | EXECUTES, stable (restored end-state) |
| COD WWII CUSA08631 | 0x80A4007C | blocked pre-launch: `CheckPrepareProcessLaunchPkgApp ret=80a4007c errorData=[12a60e3e]` → `preLaunchCheck: LNC_ISOK::0x80a4007c` |
| GT7 CUSA24769 | 0x80A4007C ×2 | same gate (HDR-calibration interpretation, one-time TV fix) |
| PlisskenDooM CUSA36666 | 0x80A4007C | same gate — ANOMALY: no-HDR homebrew; symbol unconfirmed |

## Findings
1. **PSN is a nag wall, not a kill wall**: only ONE new history entry for the whole run (`0000005C` NP-31730-4, Crew 2). Executing titles survive signed-out state; no licence/EULA fatal strings observed. "Online-required" FPGKs run; online *features* need a signed-in/patched path, not boot.
2. **0x80A4007C is a process-starter PRE-LAUNCH gate** (not authmgr, not payload path). Open question: what `CheckPrepareProcessLaunchPkgApp` checks for non-HDR titles — next step = metadata diff (param.sfo/app.json HDR/feature bits, min_fw) between blocked {COD,DOOM,GT7} and working {Crew2,SGU,GTA5,LBP3}.
3. **MKW port boot path ALIVE via kernel payload** (kill-first + fake ptype combo, first test ever): MKWV00025 rv=0x60002A0C → `GameStartBoot` → `EXEC` → stable +35 s, receipt loop fresh (`h_l=0x80020002` ladder-stage); MKWV00024 rv=0x60002C0C, MKWV00023 rv=0x60002E0C (both boot; die inside own dlsym ladder at svc_handle 0x69 / 0x80020002). Per-generation in-app LncUtil launch remains signature-gated and is superseded by payload launching.
4. Foreground oracle: `/mnt/sandbox/<TID>_000/` mount (DDP titleid unreliable for compat-style titles; 11 NPXS* system sandboxes always present).

## Console end state
LBP3 foreground, jailbreak healthy; artifacts = 5 history entries (all read) + probe receipts only.
