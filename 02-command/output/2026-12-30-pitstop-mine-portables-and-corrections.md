# WORM INTEL: mkw-pit-stop mine — architecture CONFIRMS our design; 6 ranked portables + 4 corrections (Mesa-side WSI is the likely v47+ route)

Date: 2026-12-30. deleg_f6ba5995. Clone: ATLAS ~/mkw-pit-stop-research @ ffe09d34 (unshallowed, upstream remote fetched). Pit Stop fork base = upstream f4303299 (0.1.17); we are 844 commits ahead — NEVER back-merge their recomp/runtime-gfx; import only fork-invented machinery.

## Ranked portables (file:line at their HEAD)
1. **Texheap free/re-give hooks** runtime/core/diag/texheap_hooks.{h,c} + vk_mem_upload.c:444–500 + patches-mkw-180.txt:242–246 — **10/10 patch-site words byte-verified against OUR dump (~/Downloads/mario_out)**. Requires their `site`/`set` patches.py extension.
2. **Directmem allocator**: ps5_memory.c zone split (RADV up / guest top-down hi_floor+hi_hint), 2 MiB slabs + best-fit buckets (PS4-native granularity already = their PS5_SLAB_SHIFT=21), MKW_DMEM_BESTFIT governor, scatter fallback ps5_mem_map_host (contig-VA-back-by-chunks — solves libvpx-style big-alloc failures). All sce* APIs exist on Orbis.
3. **PRT-aperture sparse arena + stale-layer unbind** (90% page-table cut): tools/ps5/ps5_mesa-prt-sparse-arena.patch — their docs ALREADY cite PS4 PRT areas (0x10_0000_0000 + 0xec_0000_0000) → transplantable to SMW mesa overlay; page_table_probe.c portable as-is.
4. **Idle compression (cold pack)**: zstd-1 frozen+cold ≤75% units, physical dmem returned, fault-unpack malloc-free (~50 µs/64KiB Zen2). Required-not-optional at our ~4.6 GB debug-SELF ceiling (their headroom is 11.7 GiB — techniques port, headroom doesn't).
5. **Mesa patch set (MIT, 1039 lines, tools/ps5/ps5_mesa-*.patch)**: monotonic-clock acquire/sync wait fixes, available-no-walk, cache-db-io-unlocked — check SMW/Crema mesa for same bugs.
6. **Dynamic fps (MKW_DYN_FPS + fps_auto.c trials)** — phase-2 gold for Jaguar DVFS.

## CORRECTIONS to our design (contradictions, verified)
1. **Guest layout**: they ABANDONED 0x7000000000-high on console (ps5-high144 coexists with RADV VA at 0x4000000000); 39-bit IPC limit is encoding-independent of placement. → measure Crema VA reservation first; 45 s regen is acceptable.
2. **Page-marks perf win (our f2789d6 tip) is dead on console** — fault/prot-watch path is the console model. Budget accordingly.
3. **Don't chase pagetableMemorySizeInMib knob** (ate 192 MiB without growing 16,384-unit pool); probe first.
4. **Mesa-side WSI** (wsi_common_videoout.c in driver) is the pattern their design chose; our app-side headless+custom-swapchain + wraps is what produced the v34 NULL-tramp gate → prefer moving VideoOut WSI INTO our SMW-mesa overlay (v47+ candidate alongside SFO attributed-libs drop).
5. Granularity: their 64 KiB economy → PS4 2 MiB native (their slab choice already matches).

## next_exact_step (console-bound, unchanged queue)
v47: (a) SFO attributed-libs drop (ready), and/or (b) mesa-overlay VideoOut WSI port — GPUScreen mine (deleg_5cebbb9d, steered) decides which has live precedent.
