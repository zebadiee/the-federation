---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-lancr3-sandbox-path-findings.md
---

# MKW LANCR3 press — sandbox module-path root cause (addendum, 2026-12-29T19:04Z)

Supersedes nothing in `2026-12-29-mkw-launcher-crash-findings-2026-12-29.md`; extends it.

## Console observation (user press ~19:04Z, host 192.168.1.177, FW 14.008, GH b19.3)
- `/data/MKWPROBE/results/ACTIVE.json`: `{"status":"ERR:dlsym_sceLncUtilInitialize","action":"launch","title_id":"MKWV00011","via":"","pid":84,"ts":1798571069,"d":"svc_handle:0x80020002"}`
- No crash, no dialog — LANCR3 fail-receipt + park protocol works as designed.
- `0x80020002` = `SCE_KERNEL_ERROR_ENOENT` returned by `sceKernelLoadStartModule`.

## Root cause
In-app sandbox does NOT mount `/system/...`; klog module paths prove the mount is `/<FsSandboxRandomWord>/common/lib/...` (observed `/nbWBhTgtiL/common/lib/libSceSystemService.sprx`). `try_load()` in v23 used the `/system/common/lib/` prefix → ENOENT → handle field held the error → dlsym failed on the bogus handle. Fix in v24 (`MKWV00024`, 'MKW LANCR4'): build path from `sceKernelGetFsSandboxRandomWord()` (already a proven libkernel import), `/system` prefix kept as second-attempt fallback.

## Artifacts
- LANCR3 pkg sha256 `f965e2bda422ba186a34e1af8e7457976de88bc891ba4ee4d0239c65703bdaa9` (on-console under `/data/pkg/`).
- Receipt captured via monitor loop `ATHENA:~/ps4drive-build/lancr_monitor.py`.
