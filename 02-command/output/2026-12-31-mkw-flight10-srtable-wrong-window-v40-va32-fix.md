---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-10 — pivot-B emitter proven EXACT on-console but srtable BO landed in direct-mem (0x200098000) not va32 window (0x4400000000); v40 one-variable fix
---

# MKW Flight-10 — v39 emitter byte-exact (ZERO 0x77/0x78, single `c003766f`, all move groups gone) yet submit-1 death persists — because the SR table sits in the WRONG window

## Press record
MKWV00062 install 21.6s, PINNED == staged `d1ac5e45…5fa793`, launch rv 0x6000230C==appId. Ladder froze at 6305 B at submit-1, zero rungs beyond, app dead ≤60s (mount gone, XMB back). No hang artifacts. Correlate LINEAGE-MATCH → EXEC_UNCONFIRMED (fail-closed: klog ring evicted the death-window line — MCP tail 40/861, harvester segments bracket but miss; documented ring-gap, classified via ladder-shape + mount death). Card delivered.

## On-console proof (walk-console-v39-verify.txt)
`srtable init ok va=200098000 size=1000 slot0=[fea00000 43 40000 27fac]` — descriptor bytes landed. IB walk (4 records): ZERO 0x77, ZERO 0x78, ZERO 0xB038/3C; ib0 24 dw / ib1 256 dw (vs flight-9's 72/304 — window/restore groups fully removed); tailT all zeros; 0x69 pointer stream byte-identical to flight-9 (76 ptrs, victim `c0026900 idx 0x81 [0x0,0x4380780]` unchanged). **BUT the single base SET `c003766f` carries `[0x98000, 0x2, 0x1000, 0]` = VA 0x200098000 (DIRECT memory), not the gate-proven va32-window VA 0x4400000000** — sandbox allocator ≠ console allocator; the gate's byte-shape never applied to the real build. mem-dump SR verification impossible (crash path writes empty mem-N).

## Standing observation (3rd constant derail)
`0xbffa7600` unchanged across flights 7/8/9 despite three different streams — fetch-derail constant while streams vary points at CP-side state (0x69 pointer derefs) rather than stream content. Flight 10's stream differs from flight 4's deep-run stream in TWO variables (no B-family writes + wrong-window table) — v40 isolates to one.

## v40 (dispatched) — ONE variable + evidence-arm
(1) `ps4_srtable_init` BO through the **va32 (0x44xxxxxxx) window allocator** — same heap as the proven quad/probe BOs — so on-console `c003766f` values == gate bytes exactly. (2) **Continuous klog capture from t-0** of launch (1-s segment loop, raw to disk) — the GPU error line gets caught IN the act, ending fail-closed inference. Rebuild boot63/MKWV00063; everything else frozen.
