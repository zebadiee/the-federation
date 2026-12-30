# WORM: v29 first-pixel flight — Mesa/RADV linked into eboot, crash localized INSIDE radv_CreateInstance (GNM/device bring-up)

Date: 2026-12-30. deleg_ab4aa515 (112 calls). Console PS4-177 14.00 GoldHEN.

## Receipt (run 2, /data/MKWPROBE/mkw_boot29.txt)
```
stage=exec pid=100 / heap / directmem_size=1073741824 alloc=512 rc=0 base=200200000
gamefn f_7003bb17f0 x0=788 x8=788 want=788 match=1   <- B2 re-proven in gfx build
stage=vk_icd_pfn pfn=0 wsi=41b7c0
icd entries ci=1233310 enum=1233b50                  <- CreateInstance/enumerate resolved
```
Then `App Crash reason=0xb` (both launches; 0x6000170C, 0x6000190C beacon). No error/history JSON — GoldHEN coredump disabled (operator toggle if rip needed).

## Ruled out
stdio poisoning, malloc stubs, CPUID/SIMD tails (all green pre-crash); WSI/glue seam fine (ICD entries resolved; 270 missing-return fixes in ps4_vk_glue4.c; mkw∩mesa collision = exactly vk_sync_finish, renamed; --allow-multiple-definition dropped, LINK_RC=0).

## Live hypothesis (v30, deleg_98cf7af2 running)
Crash = physical-device/GNM bring-up. Prime suspects: (1) autostubs stubbing `sceKernelGetFsSandboxRandomWord` instead of real libkernel import (ac_ps4_drm resolves sandbox word at runtime — stub path = bad sprx path); (2) GNM/VideoOut module load needing wonder-patch-style module-ID services ({"VideoOut",0x80000022} hint); (3) SFO/app-type delta vs SMW whose eboot runs the SAME mesa on PS4 in production. Track A = diff SMW (~/smw-build) vs link_boot4; Track B = micro-step GNM probe (MKWV00030) with receipts per call.

## Artifacts
v29 PKG 07e7bc53… (58,851,328 B, APP_VER 01.43) staged; ELF 3e8455ef…; ps4_wsi29.cpp = SMW-WSI port (VideoOut via LoadStartModule+Dlsym — OO Linux stubs are dead jmp-self).

## next_exact_step
v30 verdict = root cause + one-line fix for radv_CreateInstance. Operator optional: enable GoldHEN coredump for future rips.
