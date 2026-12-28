---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-launchpath-correction.md
---

# PS4: launch-path correction — PayLoader LaunchPad reads the USB stick (`/mnt/usb0/PAYLOADS/`), not `/data/payloads/`; the 12:52Z/13:09Z crash traces are NOT from the rebuilt loaders

Corrects the *attribution* in [[2026-12-28-ps4-pageflag-rootcause]]'s follow-up work (the loader-rebuild test sequence). The page-flag root cause itself is untouched and independently evidenced.

## What was wrong
All of today's rebuilt loaders were STORed to `/data/payloads/` (`elfldr-3138829.elf`, `elfldr-3138829-dbg.elf`, `elfldr-fix1.elf` — all byte-verified on the console). But the operator's PayLoader LaunchPad list is sourced from **`/mnt/usb0/PAYLOADS/`** on the USB stick — proven by `LIST` matching the on-screen rows exactly (`ApolloSaveToolv232.bin`, `ELFLDR.BIN` 440,168 B `4a01c236fed1b26db9c8b1b8c16c79803bf2ed1e7c821290b26b6f0992b4239b`, `ELFLDR.ELF` 437,744 B `dcce7db3658d…` = the known-good loader, `PS4HEN.BIN`, `ps4-*.bin` set). Files that appear only in `/data/payloads/` never appear in that menu.

## Consequence
**The rebuilt loaders (pristine `11616a55…` and `-dbg 4dd810f0…`) have never actually been executed.** The two crash traces captured at 12:52Z and 13:09Z (`[elfldr bootstrap] G3/G4/G5 … Kernel ptrace patched`, `A2/A3 match=0 errno=2`, `elfldr_spawn: pid N: forked, waiting for exec`, then SIGSEGV `rip 0x0 BrF 0xf9d3` / `rip 0xfc00 BrT 0xfbed`, `copyin: … nonsleeping lock`) came from a **USB payload — most likely `ELFLDR.BIN` (`4a01c236…`)** — not from either new build. Therefore the interim conclusion "both new builds die at the socksrv spawn / acmgr pattern mismatch on 14.00" is **WITHDRAWN** and untested; the acmgr-pattern observation may still be real but belongs to that other binary.

## Also corrected
Earlier note in this chain said the 12:30Z pristine launch "reached main then went silent" — with the launcher-identity error, that trace is likewise unattributed. `klog` captures that start AFTER a payload's `crt:` lines can be missed by a listener that connects late or dies across a reboot, so "silence" is not evidence of no launch.

## Remediation taken (13:16Z)
Both new builds STORed to the launcher's real directory and hash-verified round-trip:
- `/mnt/usb0/PAYLOADS/elfldr-3138829.elf` 501,008 B `11616a5550e90a633fbd8d5630a6b2c8b5a4e7fd8a2bc4d32108d02937e4efe9` **MATCH**
- `/mnt/usb0/PAYLOADS/elfldr-3138829-dbg.elf` 501,864 B `4dd810f0ae934d015eed88fff3b72cafb0c10e3fff82e3ee3d8619d7194a210d` **MATCH**
Nothing renamed, overwritten, or deleted; `ELFLDR.ELF` / `ELFLDR.BIN` untouched.

## Standing rule from this
Before any payload-launch request, `LIST` the **launcher's own directory** and confirm the target file is present there — verify by hash on that path, never assume `/data/payloads/` is the launch source. Console payload identity is established by klog `crt:`/banner signature plus launch timing, and a late-connecting klog listener must not be read as "nothing ran".
