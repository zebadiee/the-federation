---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-rea-export-map-breakthrough.md
---

# REA export-map breakthrough — mechanism identified; LANCR6 = system_exec route (2026-12-29T20:30Z)

Extends `2026-12-29-lancr5-ladder-exhausted.md`. Report: `ATLAS:~/mkw-ps4/rea-lncutil-export-map.md` sha256 `2b966357cd18fa7644f71c04e721308e1995036ed7284b9576ebf0538093edb8` (verified on both ends). REA `rea-agents` 7.2.0 + Ghidra 12.2 on ATLAS against decrypted console plain-ELF syslibs.

## Mechanism (primary evidence)
- `libSceSystemService` declares 33 VIRTUAL export sub-libs incl. `libSceLncUtil` (libid 0x26). Its NID block `#m#A`: `f-Q8Nd33FBc#m#A` = sceLncUtilInitialize (ordinal 39/81, blob 0x1105), `+nRJUD-7qCk#m#A` = sceLncUtilLaunchApp (ord 50/81, blob 0x11b5). SystemService also HOSTS the LncUtil code (Ghidra .text strings `[SceLncUtil] loadExec()...`; REA ev_c0f44b20…).
- **Zero `name#NID` export strings exist in any of the four syslibs** — name-based dlsym structurally impossible everywhere; fully explains LANCR5 (0x80020003 both keys) and file-load ENOENT (virtual lib).
- libkernel: no InnerDlsym/Dlfunc/Dladdr/FindModule APIs — runtime lookup bypass has no anchor (route abandoned).
- Retail binding (uroot FPKG i+ eboot): ordinary `libSceLncUtil.so` NEEDED + plain-name imports + NID blob; **kernel rtld resolves virtual sublibs via `SCE_KERNEL_SYSTEM_DL_AREA` at LOAD time** — no dlsym involved. `create-fself -ptype=fake` demonstrably skips that (v22b INT-0x44 trap).

## Decision
LANCR6 (MKWV00026): v22b link unchanged (`-lSceLncUtil` direct externs, NID blob alias intact) with **`create-fself -ptype=system_exec`** (fallback npdrm_exec). One press = definitive answer both ways (bind success, or identical trap = dl-area is signature-gated → pivot to signed-metadata template route).

## Classifier alignment
ATLAS `ps4_forensics.py` now classifies LANCR receipts (LAUNCH_LOOP_GREEN / LOAD_PATH_ENOENT / EXPORT_NAME_MISS / LADDER_EXHAUSTED); all three LANCR3/4/5 verdicts re-delivered correctly to MC (sha `c187235c…`).
