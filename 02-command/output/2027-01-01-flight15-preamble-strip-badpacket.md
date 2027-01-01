---
worm-record: command-output
date: 2027-01-01
lane: mkw-boot
flight: 15
tid: MKWV00069
---

# Flight 15 — v45 preamble-strip discriminator (sealed: atlas:~/mkw-ps4/verdict-f15.md)

Single fork variable (ts ring-probe preamble IB gated on `ps4_ring_base && ncand!=0`)
fired exactly as gated: submit-1 first IB is now the real 96 B app IB at 43feb14000
(v44: 32 B probe at 200092020), RINGPRE=0. **GPU completed 0 persists => probe bytes
innocent; user-side scaffold suspects exhausted.**

New wall, first explicit CP rejection in 15 flights:
`GPU Bad packet error:Reserved bit. vmid: game process, opcode:0xc0001700 0 0 0x0`
(GPU_FAULT_BAD_COMMAND_ASYNC 0xa0d0c006; cheap class — ring survives, no containment,
no cores). SET_BASE header exists nowhere in captured IBs; the rejected preamble is
kernel/GnmUserService-side with a zero/zero payload pair.

Lineage: installed bytes == gated v45 build (bf4e11a4…), auth chain
pending->pin->AUTHORIZED+ENABLED proven end-to-end.
Correlate card: EXEC_OK_NO_WRITE (park-build classifier blind spot; write credit
annotated out-of-band in verdict doc; ledger append-only).

Next: flight-16 phase = REA on ATLAS vs GnmUserService/libSceGnmDriver
sceGnmSubmitCommandBuffers SET_BASE marshalling (prereq: fetch console-decrypted
libSceGnmDriver.sprx). Artifact shas in atlas:~/mkw-ps4/SHAS-v45-staged.txt.
