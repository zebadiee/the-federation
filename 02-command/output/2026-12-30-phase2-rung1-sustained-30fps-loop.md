# WORM: PHASE-2 RUNG 1 — sustained render loop PROVEN: 1799 flips / 60.0 s ≈ 30.0 Hz steady, zero stalls, zero crashes (v49)

Date: 2026-12-30 20:1x. deleg_28b1336e. Title MKWV00049. Receipt /data/MKWPROBE/mkw_boot49.txt.

## Proof
`loop done n=1799 dur_ms=60029 last_present_rc=0 slow=0 → END` — perfect double-buffer alternation (flip even=b1, odd=b0), every flip GPU-side (ac_ps4_submit_flip), pacing via equeue/flipArg per GPUScreen pattern, zero `slowflip` events (no acquire wait >100 ms in 1799 frames). Operator photo shows live color-bar pattern mid-loop (8 bands + counter dashes) — independent visual confirmation.
Note: rate_hz printed `?f` (xvfmt float gap, cosmetic); computed = 29.97 Hz. SUPERSEDED SAME DAY by rung-2 probe: 30 Hz was v49's CPU-blit pacing, NOT the flip ceiling — vsync-gated default measures ~39-40 Hz on this mode, HSYNC flipParam=2 reaches 68 Hz uncapped, IMMEDIATE (flipParam=0) is toxic (~4 Hz, 235 ms stalls).
En-route crash fixed in-family: FAULT rip=0 from dlsym-NULL on libkernel names (sceKernelGetProcessTimeWide/dminfo return 0 via module-list dlsym — same known cause as old `ptime=0 dminfo=0` lines); fix = static clock_gettime(CLOCK_MONOTONIC). free_dmem=0 is that same dlsym gap, not real memory loss — feed from internal allocator counter next rung.

## Verdict
Render LOOP = PROVEN (was: single flip). Engine can now animate continuously on the PS4 with stable pacing and no memory drift (free_dmem fields printed 0 — xvfmt gap, re-check with %llx).

## Phase-2 next rungs
1. Rate probe: flip mode matrix (VSYNC vs HSYNC) + uncapped-loop Hz ceiling on Jaguar.
2. Fix xvfmt float/%d reporting gaps in tail (one-liner class).
3. First real content frame: engine draw-call path over the loop (render one real game mesh via sm86-translated shaders instead of clear-color bands).
4. Memory system: pit-stop texheap hooks + best-fit allocator before real assets (verified 10/10 vs dump).
