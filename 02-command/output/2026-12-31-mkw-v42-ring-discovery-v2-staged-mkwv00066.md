---
date: '2026-12-31'
lane: mkw-ps4 build-lane
milestone: v42 staged (MKWV00066) — VQ-walk ring discovery gated pos+neg; write-credit fixed; awaiting operator console cycle
---

# MKW v42 sealed — ring discovery v2 (exhaustive VirtualQuery + preamble-signature content search) staged as MKWV00066

One fork variable (`ps4_ring_probe` body only; diff `2e33ab82…`). Sandbox gate both directions: POSITIVE (planted 128 KiB ring with decoys + garbage GpuInfo) → `total=13 rwpriv=1 cands=1`, hit exact, ring-1/2.bin byte-exact, RINGPRE ×2 both parities; NEGATIVE → `cands=0` graceful exit 0. Signed parity: full 22.85 MB .text verbatim in signed eboot, v41F banner gone, v42 strings present, reloc proof intact. Chain: pkg `4b39148b5697b9f8f0846e3b4a20f277ab6e2fc734d4cb9f38664cfac0f99a44` (59,047,936 B class), eboot `3f67335c308bbe816dc8d0e7eaebe3492671c4b6455a0b7f61c572f3abcee3aa`, LINEAGE-ALL 28/28, vet PASS 85%. **Write-credit fix landed:** MKWV00066 build_index row carries populated `output_paths` (9 paths incl. `/data/MKWPROBE/ring-` prefix). Decision tree armed for flight-13: sig hit → payload dword after `0xc0001700` names the Reserved-bit fix (v43 surgical); `cands=0` again → GnmContext-with-user-ring pivot (v43 architectural). Console offline awaiting operator power + WebKitty exploit.
