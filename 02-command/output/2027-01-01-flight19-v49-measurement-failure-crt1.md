# 2027-01-01 — Flight 19: v49-minimal MEASUREMENT FAILURE (F-49-2), discriminator pending valid readout

WORM entry. tid MKWV00073 (pkg 0c83f2de7520e90e6e6643f07546d3116986fff684913acc019a58ce8b814e5e, eboot 09e35c04134c3a096edec01773f903e557c6955ffbb8a7c3ffab9b1d94192f2c, pinned from console bytes, AUTHORIZED).

Install/pin/launch clean (EXEC, focus, pid 0x7f). No ladder73 output, no banner in klog, no NOTE_EXIT past the 300 s park deadline. Silent hung process; kill clean; console healthy; zero cores.

Root cause F-49-2 (build defect, not a science result): link49 adopted SDK stock crt1.o over this port's ps4_crt1.S ("no malloc-replace needed" deviation) — stock OpenOrbis crt1 completes EXEC but hangs pre-main on PS4. Secondary risk recorded: NEEDED stripped to 3 libs vs the proven 8-lib runtime set.

Accounting: wall 16b-dmem-grant attempt-3 (A4-minimal-probe) = PENDING-VALID-READOUT. Measurement failure does not consume a hypothesis attempt; operator GO (2027-01-01, with dual-read amendment) covers the same-variable retry.

Next: v49b (flight 20, MKWV00074) — identical tiny dual-int64-directmem probe, runtime repaired to v48-proven baseline (ps4_crt1.S + heap stubs + set-equal 8 NEEDED). Delta vs v48 = program body only. Verdict chain: atlas:~/mkw-ps4/verdict-f19.md.

Also this cycle: F-49-1 errata appended to verdict-f17/f18 — directmem readouts there are AMBIGUOUS (int32_t decl truncates an s64 4608 MiB return to exactly 536870912). Sign-identity falsification (f18) withdrawn-to-ambiguous pending flight 20 int64 reads.
