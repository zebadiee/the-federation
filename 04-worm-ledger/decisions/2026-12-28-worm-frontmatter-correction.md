---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 03-operations/2026-12-28-worm-frontmatter-correction.md
---

# 2026-12-28 — WORM frontmatter correction: three sealed records lack the contract frontmatter block

## Defect
`fed verify` (104 files) reports exactly 3 errors, all `missing frontmatter block`. The records were sealed into `04-worm-ledger/decisions/` as plain Markdown (first line `# heading`), so the ICM frontmatter contract (`branch, role, worm, status, date`) cannot be evaluated on them.

## Affected files (sealed, mode 444 — NOT rewritten by this correction)
- `04-worm-ledger/decisions/2026-12-28-pkg-vet-gate-start-point.md` — sha256 `7f9464b4d4382eec12ba81952f567e8cf56b47069715fa4565d28ab6d7fcdf40`
- `04-worm-ledger/decisions/2026-12-28-ps4-fpkg-ce348780-rootcause.md` — sha256 `d3c26728abefa1ce45f88b3040254e48ae65cbcecdab14eb2bd72d8d04bf61b5`
- `04-worm-ledger/decisions/2026-12-28-ps4-fpkg-pivot.md` — sha256 `26d101e767712937c40c21f1537eaa6601079c336f57989207b75a792ce800f7`

These hashes pin the exact bytes of each defective record. Any future re-seal must show its source bytes hash-match these.

## Remediation decision (forward-only)
- `fed` v0.1.0 has no re-seal/repair verb (`fed --help`: ui, status, new, promote, verify, sync). `promote` refuses paths already under a WORM dir, and the WORM records are 444: their content must not be rewritten in place and history must not be force-pushed.
- Least invasive sanctioned fix applied: THIS appended correction record documents the defect and pins the hashes. The three originals stay exactly as sealed; their narrative content remains the authoritative record.
- Consequence: the `fed verify` error count stays at 3 until the operator sanctions either (a) a `fed` repair verb, or (b) re-sealing each record as a new ledger entry that carries frontmatter, cites the pinned hash above, and (with explicit sign-off) supersedes the original. No ledger file was deleted.

## Operational note discovered in the same pass
`fed` in Hermes-launched shells inherits a `PYTHONPATH` pointing at a Hermes py3.14 venv; the py3.13 uv tool then dies with `ImportError: cannot import name 'ArgsKwargs' from pydantic_core`. Run vault commands as `env -u PYTHONPATH fed …`.
