---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-prx-invalid-image.md
---

# PS4 debug-SELF FPKG eboot load failure: 0xa0020105 PRX_INVALID_IMAGE — root cause sealed

## The failure signature (klog, console 192.168.1.177, FW 14.00 + GoldHEN 2.4b19.x)

Every launch of the v2 probe packages (MKWV00006 / MKWV00007, 2026-12-28) produced exactly:

```
EXEC /app0/eboot.bin [user]
copyin=0xe uaddr=0xffffffffffffffff
exception 0xa0020105 PRX_INVALID_IMAGE
```

No fatal-signal block, no crash dump, and zero output files — **the app never executed a
user instruction**. The zero-output result of every probe6/7 launch was therefore a
construction of the image-load failure, not a runtime bug and not an unwritable output
path. Any "no output" triage that theorizes runtime causes against this signature is
wasting a console cycle.

## The two defects in the rejected shape

Post-mortem entirely agent-side (LibOrbisPkg `pkg_extract` of the staged pkg + byte
analysis, per the PKG VET GATE):

1. **Image shape — 0-UND static link.** The v2 eboot was linked static with **0
   undefined dynamic symbols** (imports nothing; no DT_NEEDED, no JMPREL).
   `create-fself` then emitted a SELF whose segment table ends at segment **`0x70`**
   (module-info only) with **no `0x80` SCE-relocation-payload segment**. The kernel exec
   path's SCE-reloc `copyin` had nothing to load: `copyin=0xe uaddr=0xffffffffffffffff`
   → `0xa0020105 PRX_INVALID_IMAGE` before entry.
2. **Mechanism — raw FreeBSD-numbered syscalls.** The v2 code issued 5 raw
   `mov eax,NR; syscall` sites instead of imported libkernel stubs:
   `0x97c NR=1 (exit)`, `0x9b4 NR=136 (mkdir)`, `0xa0c NR=5 (open)`,
   `0xc34 NR=20 (getpid)`, `0xd7c NR=4 (write)` (second v2 binary: 6 sites at
   `0x1aac/0x1ae4/0x1b3c/0x1d64/0x1eac/0x1f0c`, NR 1, 136, 5, 20, 4, 74).

## Structural delta: launch-validated 4b vs rejected v2

Reference `MKWVKPROBE4b.pkg` (sha256 `ba8a5c36…`, retained at ATLAS `~/pkgserve/pkg/`)
launched and wrote its probe output; the v2 builds did not. Segment tables (SELF header
scan, ATLAS):

| artifact | SELF segments | tail segment | meaning |
|---|---|---|---|
| MKWVKPROBE4b eboot (launched) | 0x11 0x0 0x31 0x10 0x51 0x20 0x71 **0x80** | 0x80 | SCE relocation payload present |
| v2 eboot_6/eboot_7 (rejected) | 0x11 0x0 0x31 0x10 0x51 0x20 0x71 **0x70** | 0x70 | module-info only, no reloc payload |

Dynamic-shape delta: the 4b eboot carries a **full libkernel import table** — DT_NEEDED
(`libkernel`, `libSceLibcInternal`) + JUMP_SLOT relocations — and ships
`sce_module/libc.prx` + `libSceFios2.prx`; the v2 eboot had 0 UND and imported nothing.

## v3 rebuild and sandbox outcomes

`build_v3.sh` (ATLAS `~/mkw-ps4/fpkg_lane/v3/`) relinked with the launch-verified recipe
(`ld.lld -pie --script=$OO/link.x`, ps4_crt1.o, crti/-lkernel -lc -lSceLibcInternal,
`create-fself --paid 0x3800000000000011`) so create-fself emits the `0x80` segment again.

`orbis_uc2.py` (Unicorn sandbox that runs the **signed SELF bytes** with an
import-resolver shim) results:

- **eboot_7 (mode-7 control, imports only)**: clean `exit(0)`, its one line written and
  captured at `/data/MKWPROBE/v8c_entry.txt`. 0 raw syscall sites.
- **eboot_6 (first v3 ladder)**: reached `L99 DONE`, but the vet-gate scan (`sysites.py`)
  found it still contained **6 raw FreeBSD-numbered sites** (`0x1b7c NR=1`,
  `0x1bb4 NR=136`, `0x1c0c NR=5`, `0x1e34 NR=20`, `0x1f7c NR=4`, `0x1fdc NR=74`) — the
  v3 rebuild had converted only the control, not the ladder. It was **refused at the gate**
  and rebuilt as **v3b**: the same source with the PS4 wrapper block replaced by imported
  stubs (`sceKernelOpen/sceKernelWrite/sceKernelMprotect/getpid/_exit`; every import
  name except `sceKernelMprotect` also appears in the launch-validated 4b eboot, and
  `sceKernelMprotect` is a real FW libkernel export per the sdk-nxg generated stubs).
- **eboot_6b (v3b ladder)**: 0 raw syscall sites, sandbox full ladder
  (`L01 → L01B → L02 → L03 → L04+ live-phdr walk → MP1/MP2 mprotect ret=0 → L99 DONE`,
  clean `exit(0)`), all kernel transitions via import trampolines.

## Shipped artifacts (PKG VET GATE cleared 2026-12-28 20:55Z)

- `MKWV00008` control, title `MKW Probe8`, eboot `eboot_7.bin` sha256
  `00ba839459ed65b2996b967a4dac13cf7971162f22005a842d3b6aa7d1060d2f`;
  pkg `IV0000-MKWV00008_00-MKWVKPROBE000008` sha256
  `f8cce818cde37bb57c09e5f70e9efa8cc45c40c20caec5125daa3f34b7501278`.
- `MKWV00009` ladder, title `MKW Probe9`, eboot `eboot_6b.bin` sha256
  `dd7da76102d28ab566f8cd95a24640c809c003486d39643fe74c30f0a2c914d8`;
  pkg `IV0000-MKWV00009_00-MKWVKPROBE000009` sha256
  `59da6f2b6aa5adb2fee2abdbd4c48eb8f9eb54994ce0ff98be4de1684618141f`.

`ps4ctl vet` on both pkgs: **PASS, CONFIDENCE 85%** (all mechanical checks PASS; the one
MANUAL check satisfied by hand: sandbox pre-run above, `/data/MKWPROBE/` proven
writable-by-app in the Probe4 era, control title shipped alongside the instrument).
Staged to `/user/data/pkg/` as `[MKWV00008] MKW VK Probe8.pkg` and
`[MKWV00009] MKW VK Probe9.pkg` (6,619,136 B each), LIST + RETR + sha256 → MATCH.
Embedded eboots proven byte-identical to the built artifacts by `pkg_extract` + `cmp`.

## Standing rule for this lane

**A debug-SELF FPKG eboot must import libkernel/libc normally (NEEDED + JUMP_SLOT; never
a 0-UND static build) and must never issue raw `syscall` instructions with FreeBSD
numbers.** Mechanism parity is proven on the final bytes with `sysites.py` (0 sites) and
the SELF segment table (tail `0x80`, never `0x70`), plus a sandbox pre-run of the signed
bytes, before any FTP STOR. A 0x70-tailed SELF is pre-decided to die with
PRX_INVALID_IMAGE; shipping one costs a console cycle for zero evidence.

## Corrected interpretation (evidence-first)

The earlier `SIGSYS / rip 0xfc00` crash block seen in the klog window belonged to
**GoldHEN's own loader thread** (thread name `GoldHENLoader` in the fault block), **not**
to our probe code. Reading it as our defect misattributed the loader's signal to the
payload for a full cycle. Rule kept: parse the fault block's `# thread name:` and module
map before attributing any crash block.
