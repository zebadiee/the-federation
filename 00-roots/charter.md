---
branch: 00-roots
role: factory
worm: true
status: locked
---

# The Federation Charter

1. **Plain text is the interface:** Everything lives locally as inspectable Markdown files.
2. **One branch, one job:** Sequential workflows live in numbered folders; agents read only what the active stage requires.
3. **Stability at the bottom:** Rules and policies live in `00-roots/`; active work lives in `output/`; finalized records are promoted to `04-worm-ledger/` and locked.
4. **Unix-first:** Rely on standard filesystem paths, Git history, and OS permissions (`chmod 444`) over fragile orchestration code.