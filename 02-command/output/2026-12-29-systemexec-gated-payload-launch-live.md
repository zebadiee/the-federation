---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-systemexec-gated-payload-launch-live.md
---

# system_exec route CLOSED (authmgr gate); kernel-payload launch is the live launcher (2026-12-29T21:10Z)

Extends `2026-12-29-zero-press-pipeline-proof.md`. Closing sequence executed fully over LAN (zero presses).

## Sequence results (verbatim highlights)
- `ps4_kill_app MKWV00025` → `KillApp rv=0`; DDP foreground → XMB. Foreground-switch gap CURED by kill-first.
- `ps4_launch_app MKWV00026` → advanced past `0x80940010`: full `PrepareProcessLaunchDir` → `GameStartBoot(MKWV00026)` → BGFT mount 0x6a → PLAYGO 6,619,136/6,619,136 → spawn attempt → **kernel refused**: `verifyHeader(1471) mail retval err -37` / `sceSblAuthMgrAuthHeader ffffffdb` / `activate_self_info:707 err 46` / `GetFsSandboxType(...) 0x80020008` → `Parent_LaunchError` modal → `GameStopped`.
- Crash entries `00000056/57` = `NPXS20001 CE-30008-1 internalErrorCode -2147352568 (=0x80020008)` (posted under ShellUI; app never exec'd). No INT-0x44 anywhere; ACTIVE.json unchanged → v26 never executed.

## Verdicts
1. **`create-fself -ptype=system_exec` is dead on GoldHEN 14.008/b19.3**: authmgr demands real SBL signing for non-fake ptypes; fake remains the only console-accepted ptype for our chain. The dl-area NID-binding question is thereby UNTESTABLE via ptype — REA unknown closed as verified-refuted-premise (route invalid, gate is signature).
2. **Launch capability is NOT the wall anymore**: the kernel payload drives the complete retail launch path (mount+PLAYGO+GameStartBoot) for installed titles. Installed, properly-signed titles spawn — in-app LncUtil wrappers (LANCR lane) are superseded for launching.
3. Next proof in flight: zero-press launch of an installed retail game (CUSA inventory enumerated first). If green, the canonical pipeline is: FTP push → payload install → kill → payload launch → DDP/klog verify — zero TV involvement end to end.

## Console health
Idle at XMB; PayLoader ready; FTP/klog/DDP live; no wedges/zombies; MKWV00025 not relaunched; new artifacts = 2 error-history entries + payload temp files.
