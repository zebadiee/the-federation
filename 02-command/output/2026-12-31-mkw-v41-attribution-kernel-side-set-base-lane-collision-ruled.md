---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: flight-11 WORM + v41 attribution verdict + lane-collision ruling (v41a adopted, rebuilt sealed)
---

# MKW v41 — SET_BASE `0xc0001700` is KERNEL-SIDE at the GNM submit boundary + lane-collision resolved

## Attribution verdict (sealed, re-runnable; ATTRIB-v41-ringpreamble.md f147dcdb)
Full `.text` imm disasm (8.99 M decoded instrs) + raw LE-dword census of the SHIPPED signed artifacts (boot40 eboot that flew f11, boot41 eboot, v41 oelf) = **ZERO hits for 0xc0001700**. Our emitter uses only 0x76/0x69/0x3f/0x77 forms; 414 console system modules scanned — `libSceGnmDriver.sprx` template builders make the other four preamble SETs but **never SET_BASE**. Sole survivor: the header is materialized kernel-side at the `sceGnmSubmitCommandBuffers` boundary; no suppression flag exists. Error tail `0 0 0x0` = payload 0 → discriminator is ring-class/vmid or prior state. **ring-N.bin on-console decides it** — the recording variable exists precisely for this.

## Lane collision + COS ruling
Parked lane session (20:24Z) injected 'v41a' + registered MKWV00064 (e73b025b); dev worker restored sealed v41, re-verified, proved deterministic relink (elf `a32950b6` byte-exact), superseded (20:34Z). COS read the full 23-line `patch_v41a_lazy_probe.py` directly: it IS our own lane's design ("COS hand-off from parked lane session; design stays THEIRS"), a single-hunk **sandbox gate fix** — ring probe self-logs land after submits in the harness, so `ps4_ring_base` was NULL at every seq≤4 record call; lazy-probe on first record makes recording actually fire in sandbox, no-op on console. **RULING: adopt v41a design, reject its artifact** (built from unknown fork state at 20:24Z — provenance inadmissible). v41-final = sealed v41 + v41a hunk, rebuilt/gated/signed/registered as MKWV00065. Append-only index keeps both registrations; supersede chain intact. No console was flown on either variant.

## Sequencing note
Two walls, two gates: f7/f9 `0xbffa7600` in-stream (pivot-B removed), f11 `0xc0001700` preamble (next v41/v42 resolves via ring capture).
