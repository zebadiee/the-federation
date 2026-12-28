---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/console-conduit-garlic-wrapper-start-point.md
---

# Console Conduit Garlic Wrapper Start Point

**Type: start-point / design-intent record. NOT an approval.** This seals what the operator
asked for, what exists today, and the two-stage design under discussion — so the design has a
fixed reference before any drafting begins. The only consent recorded here is the operator's
2026-12-28 answer to the two standing questions (see *Consent*); building either stage still
requires explicit operator sign-off in this ledger.

## Intent as stated by the operator
Make the lane-agent → Mission Control conduit **permanent** once the Mission Control handoff
works, and use it to **release the node's full potential**: drive the PS4 node to **boot
emulator ROMs** and **install/launch `.pkg`s** through a permanent, observable, gate-checked
channel ("Garlic wrapper") instead of ad-hoc curl and manual TV steps.

## Current-state baseline — conduit (live-verified 2026-12-28)
- ATLAS Mission Control (`mission-control.service`) binds **`100.65.51.5:8090` — tailscale
  only**. `127.0.0.1:8090` returns no listener (curl exit 000). Any localhost-first client
  design is wrong on this node.
- `snapshot`/POST are founder-gated (**401** without a founder session). Consequence per the
  sealed lane-agent protocol: cards currently queue in **`~/lane_agent/mc_pending.jsonl`**.
- The `atlas-mission-control` skill's documented file bridge (`~/atlas/state/ingestion_logs/` +
  `hermes_bridge.py`) **does not exist** on ATLAS. Treat the skill doc as stale until re-verified.
- Other user units present on the node (relevant as contract shape, not as ingest targets):
  `node-contract-atlas.service` (:9093), `mission-control-sandbox.service` (:8094),
  `federation-monitor-atlas.service`, `atlas-anchor.service`.

## Current-state baseline — console capability surface (hard limits)
- FTP **:2121** — read, plus **vetted STOR only**, COS-initiated.
- Bounded klog **:3232** via `ps4ctl klog`.
- FPKG app install/launch: **operator at the TV only**, today.
- ELFldr **:9021 payload unusable**: upstream loader bug strips X from shared pages; only
  PT_DYNAMIC-free statics spawn (sealed in 2026-12-28-ps4-rfork-kernel-semantics and
  2026-12-28-ps4-pageflag-rootcause — do not re-litigate here).
- Already staged on the console: `IV0000-PCSX20007_00-PS4SX2EMU0000001.pkg` (PS4SX2/PCSX2
  emulator) installed 27 Dec; `FPKG-i+` installer on the stick.
- Two debug-SELF probes gate-passed at **85%** and staged: `[MKWV00008]` (control)
  `f8cce818…`, `[MKWV00009]` (ladder) `59da6f2b…`; declared outputs
  `/data/MKWPROBE/v8c_entry.txt` / `v8l_entry.txt`.

## Stage A — permanent authenticated conduit (**UNAPPROVED design proposal**)
**Design:** lane agent posts cards to the real tailscale endpoint
`http://100.65.51.5:8090` with founder auth; endpoint/auth discovery derived from
`mission-control.service`'s actual unit + backend routes (never invented); request/response
contract-shaped like `node-contract-atlas.service`; the audit trail stays
`~/lane_agent/mc_pending.jsonl`, each line gaining `delivered_at` + `mc_id` once MC accepts.
**Makes possible:** lane evidence reaching the dashboard without a human carrier; durable
delivery proof per card.
**Risks:** founder-credential handling on ATLAS; a new attack surface on a founder-authed
service; silent queue-vs-delivered divergence if `mc_pending.jsonl` isn't the single source of
truth.
**Evidence required before building:** one card lands via the documented route and reads back
identical by `mc_id` from the same tailscale endpoint; auth mechanism named in writing; no
inferred endpoints (lane-agent protocol forbids inventing them).

## Stage B — console-side launcher adapter ("Garlic wrapper") (**UNAPPROVED design proposal**)
**Design:** a gate-vetted Debug-SELF launcher app on the console that reads a command file
under **`/data/MKWPROBE/queue/`** (written by COS over the vetted FTP STOR path), executes the
requested install/launch/emulator-ROM step, and writes a **signed result file** that the
`correlate` classifier consumes. Emulator-ROM staging goes through the emulator's own content
directory (PS4SX2), not raw filesystem pokes.
**Makes possible:** every console capability becomes observable evidence rather than a manual
TV step — install, launch, ROM boot — each closed by a correlate verdict.
**Risks:** this is the step that changes what the console does when nobody is at the TV; a
malformed command file becomes an unintended launch; the adapter's own vetting gate becomes a
single point of trust.
**Evidence required before building:** Stage A proven and operator-signed; the two staged
85%-gated debug-SELF probes (MKWV00008 / MKWV00009) executed and correlated end-to-end so the
write-credit + result-file loop is demonstrated with real hashes first.

## Consent — operator answered 2026-12-28 (replaces the two open questions)
Network-initiated app launch has been a **Tier-1 prohibition** to date. The operator's answers
below **reverse it for the allowlisted class only**, dated 2026-12-28 and attributed to the
operator; everything else is unchanged.
- Scope (verbatim): **"Emulator + homebrew allowlist only"** — the console launcher adapter may
  boot/launch only allowlisted emulator and homebrew titles. Retail game titles are excluded,
  permanently, unless a new ledger record says otherwise.
- Confirmation (verbatim): **"No — allowlisted launches run on their own"** — no per-launch TV
  or Telegram confirm is required for allowlisted targets. Non-allowlisted targets still require
  a manual TV step.

**Pinned conditions (the drafting gate — the design is only valid if it enforces all five):**
1. **Hash-pinned allowlist.** Entry = `(contentID, pkg sha256, eboot sha256, title)` in a plain
   file on ATLAS (proposed `~/lane_agent/allowlist.json`). A launch request not matching all
   pinned values is refused with verdict **`NOT_AUTHORIZED`**, and that refusal must itself
   become a card. Adding an entry is a COS action recorded in this ledger — never a runtime edit
   by the agent.
2. **Category lock.** Only titles whose content-ID class is homebrew/emulator (e.g.
   `IV0000-PCSX20007_00-…`, our own `MKWV…` probes, FPKG-i+) may ever be added; retail/PSN
   content-IDs are rejected by the validator even if a human pastes them in.
3. **Launch is an audited action, not a side effect.** Every autonomous launch appends a card
   (who/what/when + gate verdict + expected output file) **before** the command file is written,
   and `correlate` must consume the launcher's result file to close it. A launch with no
   matching result file inside the declared window is **`NO_RESULT_ARTIFACT`**, not a silent
   pass.
4. **Preconditions that veto autonomy.** Unexplained new crash bundle present, gate not PASS
   ≥80% for the exact bytes staged, clock anchor skew > 300 s, or the console mid another launch
   window — in any of these the agent degrades to a proposal and says why.
5. **Kill switch.** One named file (proposed `~/lane_agent/autonomy.off`): if present, the
   system is forced into proposal-only mode. Standing rule: network-initiated launch is
   revocable by the operator at any time, with a single sentence.

## Boundaries that stay in force regardless of approval
- **PKG VET GATE**: ≥80% confidence via mechanical `ps4ctl vet` + named deltas precedes any STOR.
- One pkg per content ID, plain names.
- **RETR + sha256 MATCH** after every staging.
- Crash evidence under `/data/sce_coredumps/**` is **never deleted**.
- `watch` is operator-started and bounded — **never cron** for launch detection.
- The lane agent publishes **proposals**; any transition to *executing* console actions
  requires explicit operator sign-off recorded in this ledger (the *Consent* section above is
  that sign-off for the allowlisted class only).
- Any capability that changes what the console does **while the operator is not at the TV**
  must be re-consented in writing first — the *Consent* section is exactly that written
  re-consent, scoped to the hash-pinned allowlist and nothing wider.

## next_exact_step
Finish the Mission Control handoff fix (founder auth against the real tailscale endpoint, or an
installed bridge once one actually exists), prove **one card lands and reads back**, then draft
**Stage A only**. Stage B drafting waits until Stage A is proven and the operator signs off on
it in this ledger.
