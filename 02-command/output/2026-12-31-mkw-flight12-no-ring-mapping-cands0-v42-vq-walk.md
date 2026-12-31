---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-12 — ring probe found NO ring mapping (cands=0); death byte-identical to f11; v42 full-VirtualQuery content-search; console offline pending operator cycle
---

# MKW Flight-12 — MKWV00065 (v41-final) landed every invariant EXCEPT the ring capture: `RINGPROBE … cands=0` twice

## Press record
Install 18.4 s, PINNED == staged `eb5caa50…519d`, launch landed (`<140> EXEC /app0/eboot.bin [user], vm#1, dmem#1`). Death ~55 s in; klog line + last-5 header list **byte-identical to flight-11** (`0xc0001700` first). Coredump bundle `/user/data/sce_coredumps/MKWV00065_1798751325/` named only. One launch; correlate EXEC_OK_NO_WRITE (housekeeping defect recurred: build_index row `output_paths=None` → write-credit impossible — fixed at v42 register).

## The negative that narrows the chase
`RINGPROBE nb=16 no ring mapping found cands=0` at init AND post-submit-1 (lazy hunk fired correctly — v41f mechanics work). GpuInfo scan source EMPTY (`SceGnmGpuInfo area 0 ('')`) and fallback walked only 12 post-Gnm-module regions. **Our context-less 4-arg `sceGnmSubmitCommandBuffers` (fork never creates a GnmContext) gives us a kernel-managed ring with NO user-process mapping** — so: (1) ring bytes unrecordable via mapping walk as built; (2) the kernel-materialized SET_BASE now has a coherent story: it belongs to ring-context bookkeeping we never established. v41f invariants all verified live: v41F banner, srtable `44fffec000` + slot0, va32 heap line, IBMAP/IBCHAIN exact, zero 0x77/0x78.

## v42 (dispatched) — one probe function, two-outcome decision tree
`ps4_ring_probe` only: exhaustive VirtualQuery walk (iterate `vq.end` to address-space exhaustion, no 12-region cap) over RW private mappings + **content-search for the preamble signature `0xc0001700` followed by `0xc0037600`**. Outcomes: found → ring-1.bin finally lands and the payload dword after SET_BASE decides the Reserved-bit fix; cands still 0 → **decisive negative proof** → pivot to proper GnmContext with user-allocated ring (the real-game architecture). Registration must carry `output_paths` (write-credit).

## Console state (operator-gated)
Console went FULL OFFLINE 21:14:20–35Z right at close (ping down, ARP incomplete, WOL ×6 no answer). GoldHEN is RAM-only → recovery = **power on + re-run WebKitty exploit**. No sandbox mount check possible (CLOSE_STATE.txt recorded; /mnt/sandbox last verified clean pre-offline).
