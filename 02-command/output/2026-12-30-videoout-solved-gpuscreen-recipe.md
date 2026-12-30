# WORM BREAKTHROUGH: VideoOut gate SOLVED by PapaGeekLab/Crema precedent — full working PS4 RADV+display recipe (app-side, no auto-load)

Date: 2026-12-30. deleg_5cebbb9d (GPUScreen/TestGPU/Crema mine; clones atlas ~/orbis-gpu-mine/). Refines 1b34866.

## The answer (boring, verbatim-proven on GoldHEN PS4, FW11 Fat + Crema FW12 refs; all public OpenOrbis syscalls, no FW-specific offsets)
- **NO AttributedLibs in SFO.** Minimal SFO: APP_TYPE=1, CATEGORY=gd, ATTRIBUTE=0, SYSTEM_VER=0 + ids. libSceVideoOut auto-load (our EEXIST 0x80020008 cause) eliminated by construction.
- Handle: sceSysmoduleLoadModuleInternal(VideoOut 0x80000022 pattern incl SystemService/UserService/AudioOut/Pad) at main start (GPUScreen main.cpp:557-564), then plain `sceVideoOutOpen(0xFF,0,0,nullptr)` (ecran_ps4.cpp:54). Calling VideoOut BEFORE the sysmodule load kills app (their CE-34878 note) — our preload-first ordering already matches.
- REGISTER: host-visible DEVICE_LOCAL|HOST_COHERENT linear B8G8R8A8 VkImages; allocate size+2 MiB; bind at 2 MiB-aligned offset; CPU addr == GPU addr; SetBufferAttribute(A8R8G8B8_SRGB 0x80000000, LINEAR, w,h,rowPitch/4) + RegisterBuffers(video,0,addrs,3,&attr) (ecran_ps4.cpp:67-96).
- FLIP: **ac_ps4_submit_flip(video,image,FLIP_VSYNC,++flipArg)** GPU-side flip IB queued behind jobs (ac_ps4_drm.c:2817-2891 — same file family we carry via SMW mesa build; Crema copy in mine). Fallback vkQueueWaitIdle+sceVideoOutSubmitFlip. Pacing via flipArg/GetFlipStatus/equeue (phase-2).
- Mesa wsi_common stays UNPATCHED; KHR_display gated off (`&& drm_device`). Display = app-side only: zero-WSI (GPUScreen pattern — simplest, ours) or --wrap=vk_icdGetInstanceProcAddr shim (TestGPU/PS4SX2). PS5_Mesa's driver-side wsi_common_videoout is NOT the PS4 pattern (corrects pit-stop note for our lane).
- PAID: create-fself --paid 0x3800000000000035 (HomebrewPAID) used by both display-working apps.

## v47 flight queued (deleg_e39e6b4c running): exact recipe applied, ladder ...→vo_open→register→magenta→flip1→PARK. Console ping-alive but HEN down — operator must re-run WebKitty; worker stages if 9090 dead + paced uninstall of MKWV00038-43 when live.

## Lane state
B1✓ B2✓ B3✓ · B5 gates all cracked except final flip: instance=0✓ physdevs=1✓ device✓ 2MiB-aligned dmem✓ GNM✓ — flip recipe now has TWO working homebrew precedents. Scout intel ROI: brother's find → GPUScreen repos → this file.
