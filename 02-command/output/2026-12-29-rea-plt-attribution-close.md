---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-rea-plt-attribution-close.md
---

# REA/Ghidra closes the v22b crash narrative — trap attributed (2026-12-29T19:50Z)

Extends `2026-12-29-lancr4-module-load-findings.md`. Analysis node: ATLAS (REA `rea-agents` 7.2.0 + Ghidra 12.2 PUBLIC native linux decompiler + JDK25; `rea doctor` ghidra all-8-green).

## Verdict (high confidence)
Console trap `rip = libkernel+0x2fdf4` is the `INT 0x44` instruction of guard stub `FUN_0002fdf0` (poison sentinel `0xa0020101`); first executed unresolved import == **sceLncUtilInitialize** stub (GOT 0x8058). Recovered `lnc_launch` @0x18a0 issues an unconditional `call sceLncUtilInitialize@plt(0x2c30)` at 0x18ac; LaunchApp call gated behind init success. Other klog backtrace frames (0x800029d6 syscall-wrapper, 0x800058b1 condvar, 0x80004ec context-capture) are crash-machinery stack-scan artifacts, not launcher frames.

## Artifacts
- Analyzed ELF `fpkg.bin` sha256 `8c5f058d2530d7b5dfaa739b81afbf83479a7db27173229017582d06800a6a36`; oelf `e763456e69b48eb2…`; eboot `f1e82f46…`; libkernel_1400 ref `197752325fce9bb7…`.
- Report `ATLAS:~/mkw-ps4/rea-v22b-plt-attribution.md` sha256 `883da0dc1a5c25fc…` (stub→GOT→JUMP_SLOT→NID map; annotations `plt_stub_sceLncUtilInitialize/LaunchApp` + `lnc_launch` set via REA checkpoints at `ATLAS:~/.hermes/mcp/rea/ghidra-checkpoints`).
- Environment lesson: Ghidra 12.x ships no macOS native decompiler (ATHENA dead-end); REA npm package name is `rea-agents` (not `rea`), REA 7.x needs JDK 25+ and Node >=22.23.4.

## Graph state
Open tracked unknown: LncUtil export-lookup surface (probe = LANCR5 ladder press). PLT-attribution and plain-name-dlsym questions closed as resolved with evidence.
