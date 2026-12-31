---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: v33 recorder root cause + fix + MKWV00056 staged
---

# MKW v33 — THE RECORDER MYSTERY IS SOLVED: create-fself truncates RW PT_LOAD past plain .data

## Root cause (proven from the SIGNED artifact — forensics ~/mkw-v33-forensics/ROOT-CAUSE-v32.md, sha 2c867ca09509e8fb…)
`create-fself` rewrites the RW PT_LOAD **filesz to the end of plain `.data`** (v32 signed eboot: filesz `0xc328` vs link-ELF `0x1b138`; identical `0xc328` in **every** eboot boot5..boot32). The mesa fork builds `-fdata-sections`, so per-variable statics (`ps4_progress_fd=-1`, `ps4_quad_fd=-1`, `ps4_log fd=-2`…) sit in orphan `.data.*` sections AFTER `.data` → **absent from the signed file → kernel zero-fills at load**. `fd=0` masquerades as "open, valid":
- `ps4_start_flight_recorder`: `fd>=0` → early-return before any log (SILENT DEATH)
- recorder ib path: `if (fd<0) return` PASSES → opens stale bss-zero `/data/MKWPROBE/flight/ib-N.bin` → ENOENT x4 (the identical flight-2 ladder lines)
- `ps4_progress`/watchdog writes → **fd 0**; `quad4_stream.txt` + `radv-ps4.log` NEVER opened.
Tail writers immune (compiled without `-fdata-sections`). **This single bug explains every recorder anomaly across all flights since boot5.**

## Ruled out from the signed artifact
Stale linkage dead: `.text` byte-identical at eboot+0x181c0 (sha 4d9a74e1…), per-function EQUAL 6/6 tree-vs-shipped, fat member == ninja object, single copy of every recorder string. Env-gating and FS-view theories also ruled out.

## v33 fix (12 edits ac_ps4_drm.c + 2 meson flags)
(A) ROOT: `-fno-data-sections` → fork statics inside SELF RW image (signed eboot RW filesz now 0x15350; the `-1` initializer bytes proven present+unique). (B) HARDENING: every writer open INDEPENDENT (`ps4_progress_ensure()`), sentinel `<= 2` (fd 0/1/2 can never masquerade as open), EVERY open self-logs rc/fd/errno through the ladder file.

## Gate (raised, zero console)
Sandbox dual-run incl. **ZERO-PARITY run recreating the on-console zero-fill** — both PASS every byte gate (quad4_stream 532 B, ib-4 60 B, progress 68 B, hang 1,481 B; transcript sha 2beba9b8…). Signed-oelf console-parity check: phdr covers fd statics, v33 strings in, v32 banner gone, functions equal 6/6.

## Staged (NOT pushed; operator-gated)
`MKWV00056` (boot56) pkg `50c2e9cccfb76b5a4778fc2434c60e2befa1cb13339c9c5133ada68cbc699d55` · eboot_boot33 `95d59fa8ad9cb8dc…` · vet **85% PASS**. tid verified free (max installed 55). SHAS-v33-staged.txt sealed.

## next_exact_step
ONE TV power-cycle (ring-hang damage is per-boot; flight 3 hung this boot) → then fully zero-press: install/pin/launch `MKWV00056` → harvest `quad4_stream.txt` (first time on-console) + flat `ib-4.bin` → decode the submit-4 CP-spin trigger (64-bit pairs already proven emitted; hunt the SR-pointer/descriptor-pair mismatch).
