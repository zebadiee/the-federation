# 2027-01-01 — CORRECTION + MILESTONE: attempt-3 discriminator ANSWERED — 4608 MiB grant REPRODUCED on this console

WORM correction. This entry SUPERSEDES the readouts in 2027-01-01-flight18-sign-identity-unmoved-paused-attempt3.md and 2027-01-01-flight19-v49-measurement-failure-crt1.md (those files stand unedited; this is the append-only correction).

Ground truth (verified via the ps4_forensics pf.Console FTP channel — the HTTP /fetch channel COS used for f19/f20 polling returns EMPTY for /data/MKWPROBE and caused two false "measurement failure" verdicts):
- mkw_boot73.txt (v49, 216 B, MDTM 20270101231159Z): dm_read1_bytes=4831838208 MiB=4608; sysmod service=0(ok) videoout=0(ok); dm_read2=4831838208 delta=0; stage=park300; stage=exit.
- mkw_boot74.txt (v49b, 217 B, MDTM 20270101234528Z): identical readout, clean exit.

Established:
1. NO hangs existed. F-49-2 (stock crt1 hang) and F-49-3 (spawn-relocation/libc hang) misdiagnoses RETRACTED. Both probes ran main to completion.
2. SCIENCE: a minimal program with SMW-verbatim sign identity (--paid 0x3800000000000035 + 136 B authinfo) + v47/v48 PKG layout receives the GAME-CLASS direct-memory grant AT PROCESS ENTRY: 4,831,838,208 B (4608 MiB) — first time reproduced on this console outside a retail title. Stable across minimal init (delta 0); sysmod SystemService + VideoOut load rc=0.
3. Grant is NOT keyed on program body, import/NEEDED footprint (3-lib and 8-lib runtimes identical), or crt1.
4. The f16-f18 "512 MiB ceiling" was the F-49-1 int32-decl truncation artifact end-to-end (0x120000000 -> 0x20000000 = exactly 536870912). Sign-identity falsification (flight 18) is WITHDRAWN: identity+layout is the grant key.
5. dmem starvation is CLOSED as a sufficient cause of the submit wall: GnmGpuInfo area 0 and SET_BASE 0xc0001700 persisted in klog (independent of any print-width bug) — the funded full build must now be re-derived.

Attempt accounting: wall 16b-dmem-grant attempt-3 CONSUMED and ANSWERED (branch: 4608 achieved at minimal).
Next single variable (queued A5): v50 = v48 body + int64 reader fix ONLY (flight 21) — confirms the funded number on the full build, then wall re-derivation from a funded full build. SMW-merge gate remains PAUSED (operator-only).
