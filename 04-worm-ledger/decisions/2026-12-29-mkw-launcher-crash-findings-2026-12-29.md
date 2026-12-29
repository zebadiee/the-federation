---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/mkw-launcher-crash-findings-2026-12-29.md
---

# MKW launcher lane — live-console findings, 2026-12-29 (WORM candidate)

Scope: Stage-B Garlic-wrapper lane (sealed consent `2026-12-28-console-conduit-garlic-wrapper-start-point.md`, sha `f80e4944774ad798…`). All claims below carry a console-side receipt; evidence paths are on ATLAS unless stated.

## Verified findings (measured on console 192.168.1.177, FW 14.008, GoldHEN b19)

1. **Queue→execute→receipt loop PROVEN.** MKW LANCR (MKWV00020, pkg sha `9d8bb75c…8bd19`) booted from tile press, read `/data/MKWPROBE/queue/ACTIVE.json`, and wrote `/data/MKWPROBE/results/ACTIVE.json` — receipt read back from PC: `{"status":"ERR:0x80960002","action":"launch","title_id":"MKWV00011","pid":74,"ts":1798559163,"d":"user_rc:0x80960002"}`.

2. **App-context user-service gate is unusable.** `sceUserServiceGetForegroundUser` returns `0x80960002` inside the FPKG app sandbox. Correct pattern (FPKG i+ `service_ps4.cpp:launch_and_wait`): never call sceUserService*; pass `LncAppParam.user_id = (uint32_t)-1` (32-byte param: size=32, app_opt=0, crash_report=0, check_flag=2).

3. **`libSceLncUtil` is a link-time-only import alias.** Debug-SELF declaring it crashes at first call: klog `Required Module Name: libSceLncUtil` + fatal `0xa0020101 PRX_NOT_RESOLVED_FUNCTION`, crash history `00000055.json` (CE-34878-0, tid MKWV00022). NIDs f-Q8Nd33FBc (Initialize) / +nRJUD-7qCk (LaunchApp) are real and identical to FPKG i+'s, but the module never loads, so they never bind. Retail-signed SELFs (FPKG i+) bind the same NIDs under `libSceSystemService`.

4. **Fix pattern (v23, MKWV00023 'MKW LANCR3'):** drop libSceLncUtil imports; resolve at runtime with already-proven libkernel imports — `sceKernelLoadStartModule("/system/common/lib/libSceSystemService.sprx")` + `sceKernelDlsym("sceLncUtilInitialize"/"sceLncUtilLaunchApp")`. Status at write time: built+pushed by lane worker; press pending — outcome to be sealed in a follow-up entry either way.

5. **MKW BOOT1 (MKWV00021) staged and installed.** Port candidate pkg `eb676a56e1de…` (46,858,240 B) STOR'd with RETR sha round-trip match; tile present in `/user/app/`. Full port verdicts: `ATLAS:~/sandbox-0106/FINDINGS-0106.md`; press checklist `ATLAS:~/mkw-ps4/console-stage/PUSH_CHECKLIST.md`. Boot report target: `/data/MKWPROBE/mkw_boot.txt`.

## Corrections / supersessions
- Earlier working assumption "app-context launch = plain imported stubs, no trick" (2026-12-29 midday) was WRONG as stated: the stubs exist and FPKG i+ uses the same NIDs, but a debug-SELF cannot bind libSceLncUtil at runtime. Superseded by findings 3–4.

## Evidence index
- Receipts: console `/data/MKWPROBE/results/ACTIVE.json`; crash history `00000054.json` (v20 user-gate abort), `00000055.json` (v22b PRX_NOT_RESOLVED).
- klog segments: `ATLAS:/mnt/atlas_arch/ps4-crashlog/klog/20261229-175448.log` (crash block lines ~395–545: registers, Required Module Name, dynamic library map).
- Lanes: `ATLAS:~/mkw-ps4/v20` (recon, probes, per-symbol NID dump `probes/getnid.py`), `~/mkw-ps4/fpkg_lane/{v22b,v23}`, `~/mkw-ps4/SHAS-v22b-staged.txt`.
- Ground-truth system libs pulled from console: `ATLAS:~/mkw-ps4/v20/recon/syslibs/`.

## Next exact step
Press MKW LANCR3 once installed; receipt outcome (OK with Probe11 visible launch, or ERR code) gets its own WORM entry — lane stays park-safe and queue-intact regardless.
