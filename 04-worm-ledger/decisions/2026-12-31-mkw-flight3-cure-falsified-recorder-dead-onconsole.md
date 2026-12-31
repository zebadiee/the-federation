---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-31'
promoted-from: 02-command (COS press addendum, operator-initiated flight 3)
---

# MKW Flight-3 press addendum — CURE FALSIFIED, containment 2/2, recorder still dying on-console (MKWV00055, 12:13Z)

## Press record (agent-side, operator 'its back' post power-cycle)
Install BGFT 13.5s; console app.pkg sha `44568b48…a88f` EXACT vs staged; PINNED from console bytes; AUTHORIZED+ENABLED exit 0; kill-first launch **rv=0x6000140C==appId**; fresh-boot condition held (SysCore/GPU re-init 12:12:5x postdates 12:08 hang; kernel tick ~2h07 = quick-boot cycle, rest-boot counts).

## Landed receipts (~/mkw-flight3-20261231/, MANIFEST sealed)
`mkw_boot55.txt` 24,239 B sha `709b6e36…` (per-build naming FIXED) · `gpu-hang.txt` 88 B sha `63e2da0e…` (O_SYNC header lands) · watchdog `d_record=4999 d_submit=16002` · correlate **CONTAINMENT_HOLD** (live, 8/8 markers, Δ0s) card delivered.

## Decisive finding
**The 64-bit-pair CURE IS emitting**: `5bSETVA2 set=0 reg=b038 lo=fff88000 pair_hi=44 va=44fff88000` ×8 incl. pre-fatal quad. Lone-low-half hypothesis **FALSIFIED**. Identical hang persists: `hung_seq=5` (first TEXSSBO quad EOP), completed frozen at 3, **no GPU exception reported** → CP-side hang (shader spin / unsatisfiable wait), NOT a VM fault. VA correctly mapped (bo17, ro 0x4000, 32-bit window). Best-supported: reg 0xb038 pair is NOT the HW PS-stage SSBO/SR pointer pair (real pointer stays zero → PS spins garbage SR), or SR-table descriptor bytes fault indirectly.

## Instrumentation defect (blocks the decode, 2nd flight running)
quad4_stream.txt / ib-4.bin / flight_progress.txt ABSENT on console: recorder still opened `flight/ib-N.bin` (ENOENT, same 64/109/140/147 lines as flight2) and quad4 writer chained behind dead recorder-init. Sandbox proves the writers; console init no-ops SILENTLY while `open` is not autostubbed — unresolved contradiction, also explains flight-2's 0 B hang body. Root-cause via disassembly required.

## next_exact_step (v33 dev, zero console writes)
Disassemble `ps4_start_flight_recorder` in `mkw_boot1_v32.oelf` → find silent init death; make recorder/quad4 opens INDEPENDENT + self-logging every open rc; rebuild boot56; sandbox gate MUST show **quad4_stream.txt with bytes** before flying; then fly — that stream names the exact offending dword/register.
