---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-dbgbuild-attribution.md
---

# PS4: attribution corrected — the 13:36Z crash trace IS our `elfldr-3138829-dbg.elf`; two launchers (USB vs GoldHEN-local) with `/data/payloads/` declared canonical; new fault signature is loader-side at the socksrv spawn

Supersedes the *binary-attribution* paragraph of [[2026-12-28-ps4-launchpath-correction]] (that entry stays immutable). Its structural finding — that `/data/payloads/` and the LaunchPad's directory are different sources which must both be hash-pinned — stands, but its guess that the crash traces came from `ELFLDR.BIN` / "a dirty-tree debug build" is **wrong**.

## Falsification (13:37–13:38Z, direct binary evidence)
`/data/payloads/elfldr-3138829-dbg.elf` (501,864 B, sha256 `4dd810f0ae934d015eed88fff3b72cafb0c10e3fff82e3ee3d8619d7194a210d`, RETR-verified) **contains** the marker strings `AENT4`, `A0: acmgr`, `B10: spawning socksrv` — the exact strings in the 13:36Z klog trace. That artifact is `3138829` + a debug-marker patch, and the patch carries the `acmgr`/`A*`/`F*` scan instrumentation, which is why `git grep` on clean upstream found nothing. The ATLAS dirty build (`~/elfldr-nxg/build/elfldr.elf`) no longer exists on disk, so it cannot be the source of today's traces at all.

## Launcher topology (settled by observation + operator ruling)
Two launch sources, two directories: **PayLoader LaunchPad** enumerates `/mnt/usb0/PAYLOADS/` (`ELFLDR.ELF` 437,744 B `dcce7db3…`, `ELFLDR.BIN` 440,168 B `4a01c236…`, `db-rebuilder-v0.2.bin` 653,884 B, `ApolloSaveToolv232.bin`, the `ps4-*` set), while the **GoldHEN-local loader** reads `/data/payloads/`. Both now hold byte-identical copies of the two current builds (`elfldr-3138829.elf` 501,008 B `11616a55…`; `elfldr-3138829-dbg.elf` 501,864 B `4dd810f0…`) — hash-verified on both paths at 13:34Z. Operator declared **`/data/payloads/` canonical** (same filesystem as the loader's own write targets `/data/MKWPROBE` and `/data/ftp`); the USB copy is a mirror.

## Also settled this window
`elfldr-fix2.elf` (501,008 B `e584b416…`, built on `90a06cf` = `3138829^` + the page-merge hunk) is **byte-identical to the pristine `3138829` build except embedded timestamps** — the minimal-delta route collapses, because that fix commit's entire diff is the hunk. Upstream `nxg-master` and `790b232` no longer exist (history rewritten); the working loader survives only as a binary, preserved at ATLAS `/home/atlas/stage/retr/console-working.elf` (`dcce7db3…`).

## New fault signature (loader-side; payload lane still untested)
Launching `elfldr-3138829-dbg.elf` on FW 14.00 (`AENT fw=14008001`) at 13:36Z, captured live on `:3232`: acmgr scan fails (`A2: before match=0 errno=2`, `A3: after match=0 errno=2`, pattern `554889e5e857c9060031c983f8010f94c189c85dc3`, kernel text base `ffffffff9dcdc000` size `0xcfe880`); ptrace-allow patched (`H1 …3ed errno=0`, `PS2 copied`); ptrace-policy primary not found (`H1: match=0 errno=2`) but fallback patched (`H3 …8e1`); `G5/G6 candebug` ok; `B5–B9` ok (`B9: pre-spawn err=0`); then `B10: spawning socksrv size=278112`, `elfldr_spawn: pid 76: forked, waiting for exec`, and **SIGSEGV with `rip: 0xfc02`, `BrF: 0xfc13`, `BrT: 0xfc01`**, `DEATH pid=76 sig=11` — all inside the loader's own 0-based image (`e_entry 0xb518`; PT_LOAD #1 `off=0x1000 vaddr=0x0 filesz=0x19b70` RWX, so `0xfc02` = file offset `0x10c02`). A sibling build faulted at `rip 0x0 BrF 0xf9d3` — same low-page region with an unstable address ⇒ garbage/uninitialised control transfer, not a fixed bad instruction. `:9021` never bound, so the ET_DYN payload lane remains **untested** and the page-flag root cause in [[2026-12-28-ps4-pageflag-rootcause]] is untouched by this entry.

## Invalid probe, recorded
The `l0.bin` gate fired at 13:29Z while `:9021` was closed landed on **GoldHEN's** FTP (`/data/payloads/l0.bin`, 69,832 B, rc 226) and produced no `/data/MKWPROBE/l0.txt`; it proves nothing about payload execution and must not count as a ladder rung. Gate uploads require `:9021` open.
