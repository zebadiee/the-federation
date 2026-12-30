# WORM VERDICT: B5 GPU path = Mesa/RADV-on-Orbis (console-proven stack ALREADY on ATLAS)

Date: 2026-12-30. Research worker deleg_68d5ef06 (33 api calls, evidence-backed).

## Correction to earlier claim
"PS4 has no Vulkan" = true natively, but WRONG as a wall statement: a no-DRM Mesa/RADV userspace driver runs Vulkan on GoldHEN PS4s, built via GNM. **Our own SMW port (00.31) ships this exact stack: `/home/atlas/smw-build/build/mesa` (mesa f44d142 + `~/smw/port/mesa/ac_ps4_drm.c` overlay) and puts pixels on TV with it.** libvulkan_radeon.a loads `/<FsSandboxRandomWord>/common/lib/libSceGnmDriver.sprx` at runtime via GetFsSandboxRandomWord + dlsym (sceGnmSubmit*, SceGnmGpuInfo). Community 2025-26 proof: orbis-ports/mesa-ps4, jl-casella/OrbisDesk (vkCreateInstance+device = 0 on console, RADV BONAIRE 0x9920), Skysbed/PCPS4 (Wine+DXVK on GoldHEN), plastikman/orbis-win.

## Engine census (hard numbers)
- MKW gfx layer is **pure Vulkan** (144 real VK1.3 entry points incl dynamic rendering, synchronization2, EDS2, timeline semaphores; ZERO GL/EGL imports) → Piglet/GL path dead, Zink-class rewrite unnecessary — RADV supports all of these on gfx7.
- gfx7 gaps to gate: vkGetBufferDeviceAddress unsupported; indirect-count/sparse emulated/buffer-only; ASTC no HW (engine has sw decode).
- v27 death was INSIDE vkCreateInstance — cause classes already catalogued on ATLAS: static-libc stdio poisoning, fake-malloc stubs, CPUID-gated blake3/SIMD tails (Jaguar=btver2).
- Engine seam exists: `sandbox-0107/ps4/ps4_vk_glue.c` dispatches vk* → vk_icdGetInstanceProcAddr (missing `return` bug in 2 wrappers — fix in v29).
- Link collision: mkw `vk_sync_finish` vs mesa `vk_sync.c` → objcopy --redefine-syms mkw gfx objects to mkw_vk_*.

## v29 build plan (staged, one-press receipt ladder)
exec→heap→directmem→gamefn match=1→vk_instance→vk_physdevs=1→gnminfo→videoout→**flip1=ok (TV test pattern)**→park.
Link recipe = `vk-icd-link-v3e.sh` (proven SMW set, clang-21 btver2 freebsd-elf). Add: stdio interposition TU, canned drmGetVersion/drmFreeVersion, WSI port from `ps4_vk_wsi.cpp.extracted` (headless surface, directmem swapchain, VideoOut register+submitFlip; NEVER submit bare binary semaphores — single in-order GNM queue device-loss rule), --redefine-syms isolation pass, vk_caps gating for gfx7.

## next_exact_step
After v28 (B2 oracle) returns: dispatch v29 build to the SAME sandbox-0107 worker (single writer), plan above verbatim. Risks tracked: 14.00 GnmDriver ABI drift unverified until gnminfo receipt lands on THIS console.
