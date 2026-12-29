---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-lancr5-ladder-exhausted.md
---

# MKW LANCR5 press — dlsym ladder fully exhausted; virtual-sublib mechanism found (2026-12-29T20:03Z)

Extends `2026-12-29-lancr4-module-load-findings.md`.

## Console observation (user press ~20:03Z, 192.168.1.177, FW 14.008, GH b19.3)
- `/data/MKWPROBE/results/ACTIVE.json`: `{"status":"ERR:lnc_ladder","action":"launch","title_id":"MKWV00011","pid":93,"ts":1798574588,"d":"h_s=69,h_l=80020002,di=-2147352573,dn=-2147352573"}`
- Decoded: `h_s=0x69` libSceSystemService loaded (valid); `h_l=0x80020002` ENOENT — `libSceLncUtil.sprx` AND `.prx` do not exist as files in the sandbox; `di=dn=0x80020003` — dlsym by plain name and by NID-string both "not found" on the valid handle. Ladder (A/B/C rungs) completely exhausted; no crash, clean park.

## Mechanism (REA export-table read, in flight, ATLAS `rea-lncutil-export-map.md`)
- Decrypted console `libSceSystemService_1400_console.sprx` (plain ELF, on ATLAS since v20 recon) declares it EXPORTS 33 virtual sub-libraries **including `libSceLncUtil`** — the "link-time alias" is a virtual export sublib, not a file on disk.
- Export entries in that blob are keyed `NID#hash#hash` (618 nid-strings vs 43 identifiers): no plain-name keys → name-based dlsym structurally cannot bind; no file → module-file load structurally cannot work.

## Remaining routes (worker ranking LANCR6 decision)
1. Runtime export-table parsing / alternative libkernel lookup API (e.g. InnerDlsym/Dlfunc-class names — libkernel name-binding is proven-addable).
2. Make fake-SELF declare lib-deps like signed FPKG i+ so the loader's virtual-sublib binding applies.
3. `sceSysmoduleLoadModuleInternal` id for LncUtil (check pending).

## Artifacts
- LANCR5 pkg sha256 `8513c123fc106715e6dcc26c4ee7639dd36fad182c8e3d9c1d679e87a66b4bd9` (on-console).
- Ladder decode table: `ATLAS:~/mkw-ps4/pkgout-v25/` + worker report.
