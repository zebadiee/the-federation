---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-6 — 0x78 Bad opcode (gfx8-era INDEX disproven on PS4 CP); vocab pinned; v36 = single-payload 0x77 window per passing template
---

# MKW Flight-6 — CP vocabulary now fully pinned by three probes: 0x76 legal / 0x77 privileged-shaped / 0x78 BAD OPCODE

## Press record
MKWV00058 install ~1min (tile 59,047,936 B — brief's byte count stale, sha gate exact `5714ba52…caf4`), PINNED, launch rv 0x6000170C==appId. ~18s: `# GPU Bad packet error:Bad opcode … opcode:0xc0007800 0 0 0x0` → crash reason 0xa0d0c006. No hang, ring untouched, console clean, one launch. Correlate EXEC_UNCONFIRMED (fail-closed: EXEC line only in 544-line launch capture — evidence gap noted) + custom receipt `CRASH_gpu_bad_packet_submit1_0x78_badopcode_no_hang`.

## Byte proof on-console (ib-1.bin sha 8e6b0d77…)
14 structurally-correct v35 pairs (`c0007800 <idx>` + `c00x76xx` values-only) incl. quad user-data `c0007800 0000040e c003760e` @0x1b0; ZERO 0x77. First `c0007800` (dword 0xC) = first window op the CP reaches → instant Bad opcode. **SET_SH_REG_INDEX is gfx8-era; this PS4 gfx7 CP does not know it.**

## The counter-template (CORRECTED 2026-12-31T15:35Z by v36 forensics — premise was FALSE)
~~Flight-4 contained a passing 0x77~~ — walk of ALL 11 flight-4 IB dumps: `0x77_count: 0` everywhere (gate/walk-flight4-all.txt). The quoted `c0017700 [0x618 …]` was flight-5's OWN rejected v34 output. No console-passed 0x77 has ever existed; console-proven SH-write grammar is plain **0x76** only. v36 therefore emits the spec-framed single-payload `0xC0007700` + offset — the one framing never executed — with an honesty flag in header comment/SHAS/dev doc.

## v36 plan (dispatched)
SR-window writes = `PKT3(0x77, payload=[(reg−0xA000)>>2] single-dword)` mirroring the passing 0x618 template, then `PKT3(0x76)` values-only window-relative. Gate: ZERO 0x78; every 0x77 single-payload. Decision tree flight-7: (A) Privilege reg again on the 0x40E window → the 0xB000–0xB3FF sub-range is genuinely privileged on game rings → **design pivot**: implement SSBO access via the SR-table/descriptor path instead of 0xB038 regs (flight-4 mem dumps already show SR table @fffec000 all-zero — the real descriptor path was never populated); (B) pair accepted → progress past submit-1, re-decode.
