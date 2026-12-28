---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-elfldr2-loader-regression.md
---

# PS4 MKW probe — elfldr2 loader regression + syscall-lineage correction (corrective)

Corrective entry superseding parts of [[2026-12-28-ps4-mkw-canary-verdict]] per WORM append-only semantics. The canary verdict and the channel model (POST ELF -> child stdout in response body; FTP artifacts under /data/MKWPROBE + MTDM freshness) still HOLD. Two claims from that entry are refined by the 2026-12-28 01:00-01:36Z COS worker run (deleg_7913d90d) and the parallel operator session (TALOS thread) transcript:

## 1. Payload syscall lineage (correction)
The earlier verdict's "payload-side FreeBSD syscall ABI fix" applies ONLY to the freestanding canary family (`canary_fbsd.S`). Audit finding: `vk_icd_probe_v2.c/bin` contains ZERO embedded Linux syscall numbers — 0 raw `syscall` instructions in the 20 MB link; kernel entry is exclusively via `libkernel`/`libSceLibcInternal` dynamic imports; SDK `libc.a syscall()` is an ENOSYS stub (`movl $0x4e`) and was never called (0 `syscall@plt` sites). Adding raw-asm FreeBSD syscall wrappers to the dynamically-linked probe (v3 experiment) was empirically HARMFUL — ctor SIGSEGV — and was rejected from final candidates.

## 2. Loader regression (new, differential-proven)
A parallel session pushed an uncommitted `elfldr2.elf` build (the "SO_NOSIGPIPE offset hygiene" variant explicitly barred from serving :9021) to the console at 2026-12-28 01:18:11Z. Differential evidence:
- Pristine `vk_icd_probe_v2.bin` (sha256 `889f2e9d18a6988a05e6d37231bf4407823967525814f0dd5dab956f99ea5ea1`) wrote `probe_out.txt` at 2026-12-27 21:20:41Z under the then-live elfldr.
- Under live elfldr2, the SAME pristine v2 SIGSEGVs (pid 130, BrT 0x20001bf10) in the Mesa ICD static-ctor phase (fault addr 0x1, rax=-1) BEFORE main opens probe_out.txt; `vk_icd_probe_v3.bin` (pid ladder 'ELF loaded and running' then SIGSEGV inside payload text, e.g. BrT 0x200010bc8) likewise.
- The 920 B static `canary_fbsd.bin` still spawns fine under elfldr2 (CANARY-OK; canary.txt MTDN advanced to 2026-12-28 01:21:26Z).
Verdict: the ~20 MB ET_DYN spawn path is broken by the live elfldr2 build, NOT by payload changes. `probe_out.txt` mtime stayed frozen at 20261227212041 across all pushes this run — its content `PROBE-V2: enter (static Crema, VK_NO_PROTOTYPES)` is stale residue, not fresh output.

## 3. Size gate (measured by parallel session, not re-probed)
Old elfldr inline-ELF socket ceiling: 385,024 B -> CANARY-OK, 397,312 B -> BrokenPipe (binary-searched ~384 KB). Gate lifted under elfldr2: 20,728,576 B SENT fully in ~1.8 s. Socket protocol is binary-only (`Unknown payload format` on text); no file-path load endpoint on :9021 (all GET paths -> `Error reading HTTP payload`). Console FTP staged by parallel session: `/data/MKWPROBE/probe_static.elf` (20,229,616 B = `vk_icd_probe_v2_static_nopie.bin`) and `/data/MKWPROBE/probe_dynamic.elf` (20,672,128 B = `vk_icd_probe_v2.bin`).

## Sealed hashes (atlas host, verified by local sha256sum 2026-12-28)
- `~/mkw-ps4/vk_icd_probe_v3.bin` = `94b7aad9d1d7bec1d9eebf945f7977c1f6b29d377f20f2b8184e96d04f536019` (20,728,576 B; final candidate; raw-syscall wrappers rejected)
- `~/mkw-ps4/vk_icd_probe_v2_static_nopie.bin` = `537695ee348fb1b7806371d0bec817cb870bc2b223721e08bb6934f35e800441` (20,229,616 B)
- `~/mkw-ps4/vk_icd_probe_v2.bin` = `889f2e9d18a6988a05e6d37231bf4407823967525814f0dd5dab956f99ea5ea1` (20,672,128 B)
- `/tmp/elfldr.elf` = `dcce7db3658d1591a38399b4ce9ba25281985db546f2c968148f80b6397dc281` (437,744 B; restore CANDIDATE — byte-identity to the 2026-12-27 21:20:41Z live loader NOT verified)
- `~/elfldr-nxg/build/ps4/elfldr2.elf` = `821032dd2b459a1d2dff5a79ded53e4f35c77373899a4b92588a4be52ace46ce` (569,392 B; regression suspect, live at :9021 since 01:18:11Z)
- `~/elfldr-nxg/build/ps4/objects/socksrv.elf` = `c13b3a076b381d5ef447d37301efcf4de580ab0e6fd2d369f38cdd961210665f`
- Variant bins (full hashes not locally sealed; prefixes per worker report): v3c `dc13af04…`, v3a `ccf3defe…`, v3d `4170c9ae…`

## next_exact_step
Restore a known-good elfldr on the shared console (POST `/tmp/elfldr.elf` dcce7db3… to :9090, or rebuild clean elfldr-nxg v1 — Tier-1 decision, console is jointly driven by the parallel operator session; do NOT self-push loaders from worker threads). Then re-push v3 (`94b7aad9…`) via sealed `push_probe.py` and require fresh `PROBE-V3: enter` banner in `/data/MKWPROBE/probe_out.txt` with MDTM advanced. If ctor SIGSEGV persists under restored elfldr1, move the probe to the launch-validated debug-SELF FPKG lane (create-fself + frozen-sfo repackage, where the SMW dlmalloc runtime is proven to initialize).
