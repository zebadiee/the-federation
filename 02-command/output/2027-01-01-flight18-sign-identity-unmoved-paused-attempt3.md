---
worm-record: command-output
date: 2027-01-01
lane: mkw-boot
flight: 18
tid: MKWV00072
---

# Flight 18 — SMW-verbatim sign identity: grant UNMOVED (attempt 2/3 MISS)

v48 = v47 with only create-fself swapped to SMW-verbatim (--paid 0x3800000000000035 + 136B
authinfo blob, sha 37be4c2c raw, verbatim-asserted from a2-src cmake:119). Program identity
proven via 3-layer equalproof: sections subset, string multiset modulo 3 literal pairs,
normalized disasm 0-diff (5,967,029 instrs), symtab zero drift. All seals PASS
(gate48 0-fail 3-parity, vet 85, signed-parity, lineage, console sha a1b03bf6… == staged,
AUTHORIZED+ENABLED).

Readout: directmem_size=536870912 UNCHANGED | SceGnmGpuInfo area 0 | same SET_BASE
0xc0001700 preamble, cheap class, ring alive, park held, killed clean.
Measurement-artifact check: SMW boot-trace line 9 uses the SAME sceKernelGetDirectMemorySize
(tail_v47.c:268) — delta is real.

Falsification ledger: f17 layout MISS + f18 sign-identity MISS => container ruled (EDEN parity),
content ruled (f17), identity ruled (f18). Remaining classes: program-body-linked SELF
capability metadata / installed-title registration (app.db) / SMW runtime request path.

Queue: PAUSED_ATTEMPT3_OPERATOR. Proposed attempt-3 (needs operator go): minimal-probe tiny
eboot with SMW-verbatim sign — discriminates program-body vs registration/runtime classes;
readout flips decision tree either way. Sealed atlas:~/mkw-ps4/verdict-f18.md.
