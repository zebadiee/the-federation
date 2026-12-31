---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-9 — window-restore FALSIFIED on-console (14 moves + 14 restores, rebase 0, same derail 0xbffa7600); v39 pivot-B ACTIVATED
---

# MKW Flight-9 — restore landed in the bytes AND the derail persisted: last packet-level theory dead; SR-table path activated

## Press record
MKWV00061 install 17.5s, RETR == staged `906ab041…c90f`, PINNED, launch rv 0x6000200C==appId. Crash ~same signature: `# GPU Bad packet error:Bad opcode. vmid: game process, opcode:0xbffa7600 0 0 0x0`, reason 0xa0d0c006. Correlate EXEC_OK_NO_WRITE + custom receipt `…WINDOW_RESTORE_HYPOTHESIS_FALSIFIED_PIVOT_B`; card delivered. One launch, console clean.

## Falsification evidence (on-console, gate-walker 0 FAILs, walk-console-restore-verify.txt)
28 × `c0007700`: 14 moves (0x40C…0x618 | 0x44E,0x40E,0x448,0x408,0x446,0x447) EACH followed by `c0007700 + 0x00000000` restore; window==0 at every packet & boundary; flight-8 victim `c0026900` resolves **REBASE 0**; all tailT zero; ib sizes grew exactly as the restores require (56→72, 296→304 dw). The fix is verifiably in the executed stream — and `0xbffa7600` STILL appears in nothing captured. Third identical constant across 7/8/9 with (a) chain exact, (b) window restored, (c) pointers at literal idx.

## What survives
Only mechanism consistent with all nine flights: the memory slot that a `SET_SH_REG_POINTER (0x69)` dereferences was **never populated** — flight-4's live dumps showed the SR table @fffec000 all-zeros — and the CP follows the resulting garbage pointer. (Noted: mem-N dumps are empty on crash-path flights; SR state only observable on deep/hang flights — v39's deep run will re-dump.)

## v39 PIVOT-B ACTIVATED (sealed §8a checklist, no new encodings)
boot62/MKWV00062: `ps4_srtable_init()` populates SR table memory (SSBO descriptor `[43FEA00000, 0x40000, 0x27fac]` et al), SR base via SH_REG_111–114 (0xA1BC–0xA1C8) in the flight-2–4-proven **0x76 header form only**; ZERO 0x77/0x78 emitted; 0xB038/0xB03C + preamble user-data writes dropped. Emitter grammar = 100 % flight-4-proven (the deep-run baseline), plus SR-table fill.
