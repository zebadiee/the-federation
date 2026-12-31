---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-8 — derail culprit NAMED: un-restored 0x77 window rebases SET_SH_REG_POINTER (0x69) -> garbage fetch 0xbffa7600
---

# MKW Flight-8 — full-capture worked; chain proven EXACT; culprit = our own 0x77 window left OPEN into the next IB

## Raw on-console evidence (ladder mkw_boot60.txt, verbatim)
```
IBMAP seq=1 ib=0 va=43feb14000 chunk_bytes=224  dwords=56  first=c0023f00 last=0 mapped=1
IBMAP seq=1 ib=1 va=43feb5c000 chunk_bytes=1184 dwords=296 first=c0026900 last=0 mapped=1
IBMAP seq=1 ib=2 va=43fffc8000 chunk_bytes=64   dwords=16  first=c0004200 last=0 mapped=1
IBCHAIN seq=1 top=0 dw=0 hdr=c0023f00 count=2 ; NEST dst=43fff90000 len_dw=70
IBTAIL x4 all bytes=64 read (zeros) — OVERRUNS_IB_END: 0 hits
```
Bad-packet klog (identical flight-7/8): `# GPU Bad packet error:Bad opcode. vmid: game process, opcode:0xbffa7600 0 0 0x0`, crash 0xa0d0c006, app-only. `0xbffa7600` exists in NO ibFULL/tailT/mem dump (streams sha-identical `b150deb8…` across flights 7-8).

## Culprit (named, byte-evidenced)
Chain walk is exact (PFD nest count=2, len 70 dw; every buffer ends on an exact-count NOP terminator; zero overruns). The derail is a **window side-effect**: `ac_cmdbuf.h:407–417` SET_SH_REG_OFFSET (0x77) moves the SH window (10 pairs in ib0, first `[0x40c]` @IB dword 0x4, last `[0x618]`) and **never restores it**. First packet of ib1 = `c0026900` SET_SH_REG_POINTER idx=0x81 → dereferences slot (0x618+0x81) instead of 0x81 → garbage pointer installed → CP fetch lands outside every BO → executes junk `0xbffa7600`. **Discriminator:** flight 4 (deep run to quad-EOP hang) has the same PFD nest + 0x69 pointers but ZERO 0x77 headers → pointers clean; every flight containing 0x77 pairs dies at submit-1. Legality ≠ harmlessness.

## v38 (dispatched): WINDOW-RESTORE fix, minimal
After each windowed write group, emit the proven-shape `c0007700` + payload `0x00000000` (restore base 0xA000) — restoring exactly flight-4's clean state for downstream 0x69 pointer packets. Keeps the accepted 0xB038 SSBO pair writes. Gate: every 0x77 window move paired with a restore before that IB's end; sandbox stream walk asserts no window is open across any IB boundary. Fallback v39 = sealed pivot-B (SR-table via plain 0x76, all 0x77/0x78 deleted, DEV-v36 §8) if derail survives restoration.

## Housekeeping
Correlate EXEC_OK_NO_WRITE + custom receipt `CRASH_…_0x77_ACCEPTED_UNRESTORED_WINDOW_REBASE_VICTIM_SET_SH_REG_POINTER_…` (card delivered). Lineage verb NO-BUILD-RECORD 4th sighting: registry row exists, scan roots exclude sandbox-0107 lane dir (TODO: add scan root in ps4_forensics, non-urgent, pinned byte-match verified per-flight).
