# WORM: v30 cracked the GPU seam — root cause pinned (libSceLibcInternal env first-touch, rdi=NULL) + SMW syslib-model delta

Date: 2026-12-30. deleg_98cf7af2 (285 calls, 4 probe flights v30b–e). Title cycled: MKWV00030 only.

## Track A deltas vs SMW (verified, not assumed)
- FsSandbox NOT a delta: autostubs count=0; real UND sceKernelGetFsSandboxRandomWord in our eboot; fsword runtime len=10 (hex varies per launch).
- **THE delta = module-handle model:** SMW links OO syslib stubs (.so) → NEEDED → kernel preloads at spawn; boot calls sceSysmoduleLoadModuleInternal(SystemService 0x80000010, UserService 0x80000011, VideoOut 0x80000022, AudioOut 0x80000001, Pad 0x80000024) BEFORE any syslib call ("calling an unloaded syslib ends the app without a word"). GNM is the ONLY runtime LoadStartModule case. (Supersedes earlier "OO stubs dead" note.)
- SFO NOT a delta (SMW = plain APP_TYPE=1 ATTRIBUTE=0x2 CATEGORY=gd).
- Link set same mesa archives; our gap was missing NEEDED syslibs → fixed in link_probe30.sh.

## Track B probe receipts (v30e verbatim, condensed)
fsword len=10; sysmod videoout rc=0 systemservice rc=0; gnm_import valid=0→(with model) ok; v30d: vo_open rc=4e110100 valid handle, attr rc=5120 pitch ok, register rc=0x80100213 (missing GPU prot — pre-fix). v30e: `FAULT sig=11 addr=38 rip=8000bb358` RET-chain: main+0x223 → radv_CreateInstance+0x55 (+0x41 first call).

## ROOT-CAUSE VERDICT
Death = same system-libc fault site from two paths (setenv / radv's first libc touch): libSceLibcInternal env/stdio wrapper, `cmp [rdi+0x38]` with rdi=NULL. **Fix: stub mesa os_get_option→NULL (xmlconfig short-circuit), never call setenv, no libc env/stdio first-touch before working interposers.** Residual attribution gap closed by v30f (StopInfo kill-capture, built staged `b3f7ea5a…`, not flown — console went dark).

## Operator task (blocking flights)
Console .177 fully down (no ping). Power-cycle → re-run HEN → enable GoldHEN servers (FTP 2121 + BinLoader 9090). v30f/v31 flight = single install+launch after.

## next: v31 (deleg_f05031d7 running) = SMW syslib model + os_get_option stub into full first-pixel build; ladder mkw_boot31.txt ends at flip1.
