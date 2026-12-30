# WORM: init_wsi NULL-jump CRACKED (wsinop archive patch) → vk_physdevs n=1 on console; new gate = apiVersion 1.0 gating zeroed 1.1 dispatch slot; one-word fix flying (v40)

Date: 2026-12-30. deleg_d2062acf (214 calls; MKWV00035–39 flown). Refines 8f32691.

## Progress chain this cycle
- v35 ext-list passthrough FAILED early (rc=-7) → strip semantics proven necessary, reverted.
- **init_wsi NULL-jump fixed** by headless-only WSI: strip ext list + `libvulkan_radeon_wsinop.a` (wsi_common.c.o `callq *-0x80(%rbp)` at wsi_device_init+0x15c → 3×nop, byte-verified). --wrap variant tested: redundant/harmful, dropped.
- **MILESTONE: `vk_physdevs n=1`** — instance + RADV physical-device bring-up completes on console (with device initialized, GPU windows, gnmwrap cached=128).

## New killer (named)
NULL-jump vk_common_GetPhysicalDeviceProperties+0x31 (`callq *0x12e8(%rdi)`) = PD-dispatch slot +0xe0 (GetPhysicalDeviceProperties2) = 0. Diagnosis via v39 dtbl-repair: repair→still 0 and gipa("vkGetPhysicalDeviceProperties2")→NULL ⇒ mesa gates core-1.1 entrypoints out of dispatch table when instance apiVersion=VK_API_VERSION_1_0 (mkw_boot_tail_v13.c:257 requests 1.0).

## Fix (flying as v40, deleg_7e3be0bf)
One word: apiVersion 1_0 → 1_1. Chain scaffolding v14 ready on ATLAS.

## Console/artifacts
MKWV00039 exec'd + RETR x3 (mkw_boot39.txt, fault rip=0). Titles 27–34 untouched. wsinop archive + v12/v13 chain + archpatch/ forensics on ATLAS. PKGs: v38 3fb1a218…, v39 6a9f92d7….

## Ladder state (green so far)
exec ✓ heap ✓ dmem ✓ gamefn match=1 ✓ sysmod ✓ GNM ✓ vkCreateInstance=0 ✓ physdevs=1 ✓ → [device props] → queue → swapchain(skip) → VideoOut flip (PENDING).
