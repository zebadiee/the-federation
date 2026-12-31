---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-7 — spec-framed 0x77 pairs ACCEPTED on game ring; new failure = fetch derail beyond IBRC capture clamp
---

# MKW Flight-7 — 0x77 windowing SURVIVES; CP derailed fetching `0xbffa7600` from beyond the recorder's 2048 B clamp

## Press record
MKWV00059 install 17.8s, RETR sha == staged `0225a542…a587`, PINNED, launch rv 0x60001A0C==appId. Full radv init → swapchain → shader compile → recorder opens → **submit-1 CPU rc=0** (ibs=3: ib0 43feb14000/224 B, ib1 43feb5c000/1184 B, ib2 43fffc8000/64 B). GPU derailed inside submit-1 ~mid-execution: `# GPU Bad packet error:Bad opcode. vmid: game process, opcode:0xbffa7600 0 0 0x0`, reason 0xa0d0c006, PID 0x64. No hang, no coredump, console clean, one launch. Correlate EXEC_OK_NO_WRITE + custom receipt `CRASH_gpu_bad_packet_submit1_0x77_NOT_NAMED_fetch_beyond_capture_no_hang`; card delivered.

## What this PROVES (byte-level, on-console ib-1.bin sha b150deb8…)
**All 14 spec-framed `c0007700` (count=0) + single window-offset pairs were consumed and left UNFLAGGED**, incl. the 0x40e SSBO quad pair followed by values-only `c0037600`; zero 0x78/conflated forms. The 0x77 windowing hypothesis is **alive** — flights 5 (conflated 0x77 → Privilege) and 6 (0x78 → Bad opcode) closed two framings; this framing works. `0xbffa7600` appears NOWHERE in the 512-dword capture (nor any shifted candidate) → CP read past the captured/clamped IBRC region: the derail dword lives beyond the recorder's 2048 B clamp (chain tail past dword 0x1ff, or a header count overshot into unmapped pages).

## next_exact_step (v37, dispatched, zero console)
Widen IBRC capture: full-IB dumps (remove 2048 B clamp, capture every chunk's true size + 64 B past each end + chain-terminator region), KEEP the 0x77 framing untouched. Sandbox gate: byte-verify full-chain capture lands on a synthetic oversized IB. Flight-8 then names the exact derail dword: candidates — (a) a packet count field overshoot (CP walks past buffer end), (b) ib2 64 B terminator region malformed, (c) jump/chain pointer wrong. Pivot-B (SR-table via plain 0x76 only) remains pre-designed fallback, NOT forced.

## Housekeeping
v36 lineage NO-BUILD-RECORD again at correlate (build_index HAS the record — classifier blind spot, third sighting; annotate out-of-band, ledger stays append-only).
