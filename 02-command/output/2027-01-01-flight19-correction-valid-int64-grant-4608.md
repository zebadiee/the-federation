# 2027-01-01 — Flight 19 CORRECTION: valid int64 grant readout 4608 MiB (supersedes F-49-2)

WORM correction entry (append-only; supersedes the verdict section of eac6032 F-49-2, evidence below).

F-49-2 ("no ladder73 output, silent hang, stock crt1 stuck pre-main, measurement failure") was a READ RACE:
the poll window closed before the probe's 300 s park expired. Ladder /data/MKWPROBE/mkw_boot73.txt completed at
MDTM 20270101231159Z == launch 23:06:58Z + park300 exactly, final line `stage=exit` (clean natural exit).
Probe ran main -> BOTH reads -> park -> exit. Stock crt1 completed entry to main; zero cores; payloader ready;
no Bad-packet/containment/gpu-hang evidence (absence declared).

VALID READOUT (int64, MKWV00073, SMW-verbatim identity + v48 layout, minimal program):
dm_read1 (entry, pre-init) = 4831838208 B = 4608 MiB; dm_read2 (post SystemService+VideoOut) = 4831838208, delta 0.
The tiny program receives the GAME-CLASS grant at entry. Provisioning identity+layout WORKS.

Consequence for the wall: every earlier 536870912 reading (f15-f18) equals int32 truncation of 4831838208
(low32 0x20000000). With F-49-1 the 512 MiB clamp on the FULL program was never proven. Sole open variable:
full-program (v48 body) grant width at int64.

Accounting: attempt-3 CONSUMED with a valid discriminator result (not a measurement failure). v49b minimal
re-fly cancelled as redundant — the discriminator already answered.
Next (operator gate): flight 20 MKWV00074 = v48 body + int64 decl fix ONLY. 4608 -> dmem wall never existed,
resume GPU-state lane; true-512 -> mesa/gnm import-footprint bisect.
Verdict chain: atlas:~/mkw-ps4/verdict-f19.md (CORRECTED 23:20Z); ladder copy ~/mkw-flight19-20270101/ladder_MKWV00073.txt sha 1971df3c.
