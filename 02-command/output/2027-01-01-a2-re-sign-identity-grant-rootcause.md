---
worm-record: command-output
date: 2027-01-01
lane: mkw-boot
flight: a2-re
---

# A2 RE milestone — dmem grant root-caused to sign-step identity (SMW build chain)

deleg_15512a1b, note atlas:~/mkw-ps4/a2-self-grant.md (sha 08a01a40…, 170 lines):
- SMW app.pkg full RETR read-only: 5,764,743,168 B sha c8412e04… (size-verified vs console LIST).
  SMW inner PFS unsigned/scattered-block -> eboot byte-carve OPEN (parser gap documented, not blocking).
- Three-way SELF/pkg diff (ours-v47 / grant-proven EDEN control / SMW): fSELF container fields
  (keytype 257, attrs 0x12, flags 0x22, Paid 0x11/FAKE, npdrm 3) IDENTICAL ours-vs-EDEN -> headers
  ruled out. Content set ruled out by f17 (SMW ships NO right.sprx). No GoldHEN dmem code -> stock kernel.
- ROOT CAUSE: kernel dmem budget keyed on provisioning identity embedded by create-fself.
  Ours: --paid 0x3800000000000011 (default) + zero authinfo -> 512 MiB on console 177.
  SMW: --paid 0x3800000000000035 --authinfo <136B blob> (toolchain/ps4-love-style.cmake:149-153,
  scripts/configure-smw.sh:17) -> game-class 4608 MiB, console-proven via SMW boot-trace.
- FIX-1 (attempt-2, v48): sign48.sh byte-for-byte SMW invocation. FIX-2 decomposition runs, FIX-3
  -ptype exploration ranked last (EDEN parity kills prior). Do-not-fly ruling on further pkg/SFO changes.
- v48/MKWV00072 build dispatched (deleg_532f56b8) with pre-sign elf equality assert (fd32c9e4 == v47).
