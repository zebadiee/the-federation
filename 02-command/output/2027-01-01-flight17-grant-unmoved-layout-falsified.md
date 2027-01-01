---
worm-record: command-output
date: 2027-01-01
lane: mkw-boot
flight: 17
tid: MKWV00071
---

# Flight 17 — v47 grant-layout flight: directmem grant UNMOVED; layout theory falsified

Single variable: right.sprx-in-PKG (sha-verified) + SFO ATTRIBUTE=2 + gd + paid entry; fork bytes
byte-identical to v46 (lineage PASS). Chain: gate 0-fail, vet 85, signed-parity PASS, console RETR
sha 2b4cac1a… == staged exact, AUTHORIZED+ENABLED.

Readout (mkw_boot71.txt): category={gd} BIG_APP 01.74 reached the launch path, but
**directmem_size=536870912 unchanged** (gate was 4831838208). SceGnmGpuInfo area 0 + kernel
SET_BASE Reserved-bit 0xc0001700 persist (15th consistent). Ring alive, cheap class, park held,
killed clean.

Conclusion: pkg-layout attrs are NOT sufficient for the dmem grant under create-fself --paid.
Next (A2, attempt-2 of wall 16b-dmem-grant): SELF metadata side — SMW eboot.bin SELF-parse vs ours;
GoldHEN/orbis kernel path for the grant; ranked fixes for attempt-3. Fork untouched; SMW-merge
stays PAUSED pending operator go.

Sealed: atlas:~/mkw-ps4/verdict-f17.md; ladder /tmp/ladder71.txt; SHAS-v47-staged.txt; obs via mon17.
