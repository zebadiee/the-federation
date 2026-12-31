---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-5 v34 cure live + CP names bad packet (privileged 0x77) + v35 plan
---

# MKW Flight-5 — v34 fix shipped & ran on-console (byte-proven); CP REJECTS v34's packet form: new class `CRASH_gpu_bad_packet_submit1_no_hang`

## Press record
MKWV00057 install 17.4s, RETR sha == staged `8985f750…4328e`, PINNED (eboot `a2375f5b…`), launch rv 0x6000140C==appId. ~5.7s later: **no hang, no chart-hold** — `# GPU Bad packet error:Privilege reg. vmid: game process, opcode:0xc0027700 0 0 0x300c` → App Crash `reason=0xa0d0c006`. First time the GPU itself pointed at our packet. Correlate: no known class fit → custom receipt → **EXEC_OK_NO_WRITE**; card `2026-12-31-MKWV00057-EXEC_OK_NO_WRITE.md`. One launch, console clean.

## v34 fixes CONFIRMED live on-console
Banner `MKW-BOOT1v34 …set-sh-reg-header-index-fix`, `RECORDER v34 independent opens`, and `progress open ok fd=19` (flight-4 self-log bug fixed). On-console `ib-1.bin` (sha `2cf1054f…`): **8× c0027700** SETs `[0x40c/0x44c/0x48c/0x4cc/0x50c/0x54c/0x640/0x44e]` + c0017700 [0x618], **zero** flight-4 reg-as-payload forms — reg-in-header defect dead.

## New trigger (from cikd.h + CP verdict)
`(hdr>>8)&0xFF == 0x77` = **SET_SH_REG_OFFSET** (payload = window offset), NOT the indexed-SET the v34 doc assumed — v34 conflated offset+values in one packet and this ring's CP flags 0x77 **privileged**. Plain 0x76 SETs pass unflagged in the same dump → the accepted vocabulary exists; our SR-window (0xB000-family) encoding is wrong.

## v35 fix (dispatched, zero console)
Emit the genuine gfx7 windowed pair: `PKT3(SET_SH_REG_INDEX 0x78)` payload `[0x40E]` then `PKT3(SET_SH_REG 0x76)` values-only (no 0x77 OFFSET packet anywhere); sandbox gate byte-verifies `c0027800`+`c0027600` pair, ZERO c0027700. If CP still rejects a correctly-framed 0x78 → next suspect is ring-side/kernel SH_REG window setup (not packet-level).

## next_exact_step
v35 staged → flight 6 (same-boot fly is proven; no power-cycle needed).
