---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-lancr4-module-load-findings.md
---

# MKW LANCR4 press — module load PROVEN, name-lookup refuted (addendum, 2026-12-29T19:30Z)

Extends `2026-12-29-lancr3-sandbox-path-findings.md`.

## Console observation (user press ~19:30Z, host 192.168.1.177, FW 14.008, GH b19.3)
- `/data/MKWPROBE/results/ACTIVE.json`: `{"status":"ERR:dlsym_sceLncUtilInitialize","action":"launch","title_id":"MKWV00011","via":"","pid":90,"ts":1798572608,"d":"svc_handle:0x69"}`
- `svc_handle:0x69` = REAL module handle -> `sceKernelLoadStartModule("/<FsSandboxRandomWord>/common/lib/libSceSystemService.sprx")` SUCCEEDS in app context. Sandbox-path law confirmed live.
- Additional v24 code finding: v23's handle test accepted zero-extended 64-bit error (`0x80020002` passed `h>=0` unsigned) — fixed to signed-32 test in v24.
- `sceKernelDlsym(h_sys, "sceLncUtilInitialize")` FAILS on the valid handle -> libSceSystemService does not export that name via dlsym lookup.

## Remaining unknown (single layer)
Which key binds init+launch: NID-strings (`f-Q8Nd33FBc`, `+nRJUD-7qCk`) on the same handle, or explicit load of `libSceLncUtil.sprx`/`.prx` + dlsym (name or NID-string). LANCR5 (MKWV00025) press = one-shot ladder enumerating ALL variants with raw rcs in receipt diag.

## Artifacts
- LANCR4 pkg sha256 `e88d05b6086536b5a6cc0cba49fd7f387bd88bdc7f2fec68253a996c191e07c3`; eboot sha `20636f16544ffbf9…`; vet PASS 85%.
- REA unknowns: `unk_4861c209…` (export-lookup surface, open), `unk_016d240c…` (required achievement, open). REA ghidra provider being provisioned on ATLAS (Ghidra 12.2 linux native decompiler; none exists for darwin).
