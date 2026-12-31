---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-11 — FIRST fully-captured GPU death chain; rejected header = ring-preamble 0xc0001700 (SET_BASE, Reserved bit) OUTSIDE every IB; v41 ring-level recording
---

# MKW Flight-11 — the net caught it: CP rejects the RING PREAMBLE, not our IB stream

## Press record
MKWV00063 install 0.97s, PINNED == staged `c2ed0b32…62393`, launched with klog_live streaming from t-36s (crash-harvest paused for :3232 exclusivity, re-armed after — sanctioned tooling, not console touch). Death ~2 s after submit-1. One launch, console clean.

## THE CAPTURED CHAIN (verbatim, klog seg001:518+)
```
# GPU Bad packet error:Reserved bit. vmid: game process, opcode:0xc0001700 0 0 0x0
# exception: 0xa0d0c006 (GPU_FAULT_BAD_COMMAND_ASYNC) proc 133 eboot.bin
GPU failed to become idle within 500 ms after submitDone (0xa0003028)
Unit Statuses: CP/CPF/CPG GUI_ACTIVE Busy, fixed-function all Idle
Last 5 PM4 headers processed: 0xc0001700, 0xc0037600, 0xc0027900, 0xc0027600, 0xc0027600
```
Coredump bundle exists at `/user/data/sce_coredumps/MKWV00063_1798744239/` (named only, untouched — Tier-1).

## v40 VERIFIED correct on-console
`srtable init ok va=44fffec000` + va32-heap self-log; `200098000 hits=0`; single `c003766f [fffec000,44,1000,0]` == gate bytes; ZERO 0x77/0x78. **The SR-table VA window was NOT the culprit** — and the signature MOVED: flights 7/9 (with 0x77s) → `Bad opcode 0xbffa7600`; flights 10/11 (zero 0x77, pivot-B) → `Reserved bit 0xc0001700`. Two different walls in the same 2 seconds: the pivot-B stream removed the old derail AND exposed the preamble rejection that was always the next gate.

## The new suspect
`0xc0001700` = SET_BASE-family header, FIRST dword of the per-submit **ring preamble** (before any IB — appears in ZERO ibFULL dumps; source-side grep: only a shader-ISA data blob in the linked ELF, no emitter found in ac_cmdbuf.h/radv_queue.c/ac_ps4_drm.c/boot C). Attribution open: our ring-writer vs GNM-framed wrapper vs kernel-inserted base-setup missing from our synthetic ring context.

## v41 (dispatched, one variable)
Ring-level recording: dump the first 16 dwords ACTUALLY written to the game ring per submit → `/data/MKWPROBE/ring-1.bin` — plus source hunt for the 0x17 emitter (tail C ring writer, GNM wrapper headers, and whether a legit game ring pre-establishes the base so the header is never re-emitted). Then drop/replace the header in v42.
