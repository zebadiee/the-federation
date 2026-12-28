# 2026-12-28 — FPKG probe crash root-caused offline; lane limitation sealed

## Root cause of CE-34878-0 (zero-output class), established with zero console actions
- Installed `/user/app/MKWV00005/app.pkg` is byte-identical to the build (sha256 `093804fbb9f394f5…`) → no staging/installer corruption; the fault is binary-intrinsic.
- Probe5's pre-sign input was an **ET_DYN PIE** (24 runtime RELA/JUMP_SLOT, GOT-dependent crt1). `create-fself -ptype=fake` re-signs ANY input to `e_type 0xFE10 (ET_SCE_EXEC)` and rewrites program headers into its own 2-LOAD layout; the kernel then runs **no dynamic linker**, so GOT slots stay zero and `_start_ps4_c` calls `main` through a zeroed GOT → crash before any probe code.
- Diff vs the launch-validated `MKWVKPROBE4b`: identical SELF segment chain (`0x11/0x00/0x31/0x10/0x51/0x20/0x71`), identical e_type, identical PAID (`create-fself` default = frozen recipe `--paid 0x3800000000000011`), entry page R-X in both. **The only material difference: 4b's pre-sign input was static ET_EXEC with GOT resolved at link time.** Imports (`libkernel` only) resolved fine — never reached.
- **Standing rule derived:** any eboot destined for the FPKG/debug-SELF lane must be built **static non-PIE ET_EXEC, 0 RELA / 0 UND** before `create-fself`. ET_DYN/PIE inputs are structurally incompatible with that lane.

## Lane limitation (correction to an earlier COS claim)
The FPKG/debug-SELF lane **cannot reproduce the shared-page geometry at eboot exec**: `create-fself` merges overlapping LOADs, so every signed eboot has an R-X-only entry page, and the elfldr last-writer-wins `mprotect` defect is unreachable through it. What the lane CAN establish: that the entry page executed with X, the kernel's live mapped phdr table (walked via auxv), and runtime `mprotect` return codes on that page. The page-flag root cause itself remains proven by the elfldr canary pair (`canary.elf` fail / `canary_old.elf` pass), not by this lane.

## Sandbox fact (live evidence)
An FPKG app can create and write files under `/data/MKWPROBE/`: `probe_out.txt` (49 B, banner `PROBE-V2: enter`, MDTM 2026-12-27 21:20) predates this session. The app-sandbox output-path concern is therefore cleared for that directory.

## Staged under the PKG VET GATE (first application of the gate; confidence reported before staging)
- `MKWV00006` (`[MKWV00006] MKW VK Probe6.pkg`, 6,619,136 B, sha256 `7cfbaf2e0dda2bdf2a7ca31d5dd4421fc381fb3fb62e8bbfff623281cd8ffe96`) — staged probe, confidence ~85%.
- `MKWV00007` (`[MKWV00007] MKW VK Probe7.pkg`, 6,619,136 B, sha256 `e7967445ae5a0553667c9b0e2e0c92ef7d14378e57c1583d685fb3715caaf2ed`) — control (writes one line, exits), confidence ~90%.
- Gate evidence: `pkg_extract` embedded `eboot.bin` byte-identical to build; pre-sign 0 RELA/0 UND; phdr/SELF-chain diff vs the validated reference; SFO re-parsed (TITLE_ID/TITLE/VER/CONTENT_ID/CATEGORY/APP_TYPE). RETR+sha256 MATCH from `/user/data/pkg/` on both.
- Probe6 ladder writes each line as its own raw write to `/data/MKWPROBE/v2_entry.txt`: `L01` (pid/main/open) → auxv walk (`AT_PHDR/AT_PHENT/AT_PHNUM/AT_ENTRY`) → live ELF header → 16 bytes at live entry → one row per live PT_LOAD with per-page OR-merged prot + `<MIXED-PAGE>` → `MP1` `mprotect(entry,RWX)` / `MP2` restore → `L99 DONE`. Decision table validated by fault injection on Linux builds of the same source (crash at step k ⇒ exactly k−1 lines on disk).

## Housekeeping
The two `MKWV00005` pkg copies under `/user/data/pkg/` and one under `/mnt/usb0/PKGS/` were deleted **by COS on operator instruction** (`you do it`), not by the operator; `/user/app/MKWV00005/` (the installed tile) remains.
