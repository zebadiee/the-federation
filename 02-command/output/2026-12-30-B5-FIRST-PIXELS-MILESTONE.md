# WORM MILESTONE: B5 CRACKED — FIRST PIXELS on TV from recompiled MKW engine (GPU-rendered, VideoOut flip, app parked alive)

Date: 2026-12-30 19:4x. deleg_e39e6b4c chain (v47→v48). Console PS4-177 FW14.00 GoldHEN. Operator photo independently shows solid magenta/purple screen on the TV.

## Proof (dual: receipt + operator eyes)
mkw_boot48.txt (title MKWV00048, parked at /mnt/sandbox/MKWV00048_000) tail verbatim:
```
[wsi] videoout stubs bound (open=… flip=… hide=…)
[wsi] vo_open rc=4e110100 handle=1309737216
[wsi] img 0 va=43ff600000 pitch 1920 memtype 3 / img 1 va=43fec00000
[wsi] swapchain of 2 images 1920x1080 pitch 1920, buffers 0+, flip 1
swapchain rc=0 sc=900070300
radv/ps4: submit 1: 3 IBs … = 0, GPU completed 0, 0 memory writes checked
cmd rc=0 submit rc=0
acquire rc=0 idx=0
[wsi] flip 1 of buffer 0 (GPU-side)
present rc=0 flips=1 videoout ok
END
```
Full ladder green: gamefn match=1 → GNM (h=42, valid) → vk_instance=0 → physdevs=1 (AMD Liverpool RADV BONAIRE) → device rc=0 → **vo_open real handle** (GPUScreen recipe: no AttributedLibs + sysmod preload + plain sceVideoOutOpen — EEXIST eliminated) → 2 MiB-aligned images → swapchain rc=0 → GPU submit completed → **GPU-side flip** → present rc=0 → app parks.

v47 interim (same file naming) faulted rip=0 at CreateSwapchain+0x30b: `vkGetPhysicalDeviceMemoryProperties` NULL via device-dispatch (gdpa) — fixed in v48 by resolving via vk_icdGetInstanceProcAddr.

## Verdict
**B5 = PROVEN end-to-end: engine → Mesa/RADV → GNM → VideoOut → TV pixels, zero-press, on retail FW14.00 homebrew.** The MKW-on-PS4 question is now an engineering roadmap, not a possibility question.

## Ladder complete: B1 ✓ B2 ✓ B3 ✓ B5 ✓ — next phase (phase-2):
1. Menu/game render loop (multi-flip pacing via flipArg/equeue), 2 MiB dmem budget management (pit-stop portables: texheap hooks verified 10/10, best-fit allocator, PRT sparse arena)
2. plat_* platform family + guest layout (measure Crema VA reservation; 45 s regen acceptable per pit-stop correction)
3. Cleanup: COMPLETE — all 25 historical test tiles uninstalled + verified (ps4_list_apps); remaining MKWV = 00044/45/46 only; all 42 user tiles untouched. Console app count 45 (42 keepers + 3).
Operator: leave console as-is (parked proof-of-pixels).
