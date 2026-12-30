# WORM: v31–v34 flight series — allocator + GNM load FIXED on console; RADV device initialized; blocker = WSI device-dispatch NULL-jump

Date: 2026-12-30. deleg_c8958be0 (103 calls, 4 flights: MKWV00031–34). Refines fed841f.

## Fixes PROVEN on console (systemic, reusable for whole lane)
1. **Allocator:** OO libc.a calloc tail-jumps sceLibcMspaceCalloc with NULL ctx on debug-self procs → `--wrap=malloc/calloc/realloc/free/memalign/posix_memalign/aligned_alloc` to dlmalloc ps4_replace_* ⇒ **vkCreateInstance rc=0** (was: fault class across 4 runs at rip 8000bb358).
2. **GNM load:** runtime LoadStartModule(/<fsword>/common/lib/libSceGnmDriver.sprx) works on FPKG once sysmodules preload (handle 128, dlsym OK). GetModuleList CANNOT see app-loaded sprx → overlay's own re-load ENOENT killed via `--wrap=sceKernelLoadStartModule` returning cached handle.
3. v34 receipt (mkw_boot34.txt x3 identical): GPU address windows 4000000000 (16 GiB) + 4400000000, EOP event queue ok, sceGnmAddEqEvent ok, **`radv/ps4: device initialized`**.

## New blocker (v35 in flight, deleg_d2062acf)
After device init: FAULT sig=11 rip=0 = `jmp *NULL` — wsi_device_init resolves vkGetPhysicalDeviceMemoryProperties via radv_wsi_proc_addr (tail-jmp trampoline `mov [rdi+disp],%rax; jmp *%rax`) while ICD device-dispatch slot still zero. Frames: radv_physical_device_try_create+0x935 → radv_init_wsi+0x51 → wsi_device_init+0x15f.
Fix ladder: (1) ext-list passthrough (our wsi without() filter pre-CreateInstance) — one line ps4_wsi29.cpp; (2) dispatch-slot install before init_wsi; (3) headless-only WSI (drop KHR_surface branch; flip path is VideoOut-direct anyway).

## Console state
No parked app (v34 faulted out), no magenta yet. Titles 27–30 untouched; 31–34 are our cycle IDs. Artifacts ~/sandbox-0107 stage-boot1v{5..8} all PKG-OK; lane pitfalls recorded in skill mkw-recomp-linux-build (wrap=valloc breaks create-fself; GetModuleList blind to app-loaded sprx; boot5/v5 sed trap).

## next_exact_step
v35 flight result → flip1 = first pixels. Fence op 2577c2df00d76078de11f467 remains unestablishable (named twice, benign).
