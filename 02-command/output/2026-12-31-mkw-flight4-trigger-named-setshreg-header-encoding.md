---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-4 recorder-live on-console + submit-4 trigger NAMED
---

# MKW Flight-4 — recorder LIVE on-console; CP-spin trigger NAMED: broken gfx7 SET_SH_REG header encoding in the fork emitter

## Press record
MKWV00056 (v33) install BGFT ≤30s; console pkg RETR sha == staged `50c2e9cc…` exact; PINNED; launch **rv 0x60000F0C==appId** (pid 0x4a); hang contained (chart frame → menu); correlate **CONTAINMENT_HOLD** (live provenance, Δ0s; first-pass HANG_ESCALATION mis-verdict was a fixture-excerpt error, corrected + annotated). Housekeeping incident disclosed: worker kill-helper reused a launch runner → ONE unplanned relaunch (`0x6000110C`), kill-only'd ~90s, containment held post-hang resubmits, console survived.

## Recorder vindicated (first fully-live on-console run)
Markers: `recorder init (flat primary)`, `quad4 stream open ok fd=20`, `recorder ib open ok fd=24` ×11, `recorder code open ok fd=25`. Files (28-entry MANIFEST, ~/mkw-flight4-20261231/harvest/): ladder 28,490 B `70a5c9f8…` · **quad4_stream.txt 2,714 B `a08af5f6…`** · **ib-{1,3,4,7,…28}.bin flat real bytes** (ib-4 `6ff809af…`) · mem-N ×11 (mem-4 `fa719a8d…`) · code.bin 16,448 B · flight_progress.txt 11,895 B · radv-ps4.log 9,366 B · gpu-hang.txt header-only (body→ladder 256–273, residual). Missing self-log: `progress open ok fd=` never fires though the file lands (branch defect).

## TRIGGER (decode ~/mkw-flight4-20261231/DECODE-FLIGHT4-v33.md)
Hang identical (hung_seq=5, completed=3, submitted=28, no GPU exception). Offending packet at ib1 VA `0x43feaa83b0`: quad **SETVA2 header index-base left at 0 (SH 0xA000) while the target register sits in payload dword 1** → hardware writes `PS_WAVE_SIZE(0xA000)←0xE`, `PS_INPUT_ARRAY←0xFFF88000`, `PS_PARAM_GEN←0x44`; **intended 0xB038 pair never physically lands**. (Flight-3's "wrong register" suspicion: right family, wrong mechanism — the EMITTER mis-encodes every SET in the stream.) `DRAW_INDEX_AUTO` @+0x3f0 then launches PS waves on trashed wave-control regs → CP/ME wedge, no VM fault. mem-4: SR table @fffec000 all-zeros; SSBO descriptor `[43FEA00000, 0x40000, 0x27fac]` sitting at fff88000+0, i.e. written where the bad SET pointed.

## v34 fix (queued, zero console)
Correct the 5bSETVA2 emitter to gfx7 header-index encoding (`lo16 = 0x76<<8 | (reg−0xA000)/4`, payload values-only; `SET_SH_REG_INDEX` for 0xB038's `0x40E` index); sandbox gate must byte-verify the corrected stream headers; fix `progress open ok fd=` self-log branch; rebuild boot57; vet+stage.

## next_exact_step
v34 staged → operator power-cycle → flight 5. If PS waves launch on sane regs, the TEXSSBO wall should finally fall — and if it still hangs, the SR-table-zero evidence points next at descriptor-buffer init.
