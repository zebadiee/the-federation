---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: 2026-12-18
system: hermes-chief-of-staff
---

# ADR: Hermes COS Compaction Routing & Single-Slot Timeout Fix

## Context & Symptom
The `chief-of-staff` profile appeared to ignore its 75% compaction threshold (~196,608 tokens on a 262,144 context window) and rode up to ~97%, causing stalls on main turns.

## Root Cause
Not a threshold misconfiguration. Both llama servers (`TALOS` and `ENOCH`) run with `total_slots: 1`.
- `tandem_proxy.py` (`127.0.0.1:8089`) serves `TALOS` (`127.0.0.1:18080`) for payloads under ~131K estimated tokens, and scales up to `ENOCH` (`100.70.245.90:8080`) above ~131K tokens.
- With no `auxiliary.compression` block set, compaction inherited `aux "auto"` → `:8089`, contending with the active turn on the same single slot.
- Result: 300.0s request timeout × 3 attempts → 600.1s ceiling → deterministic fallback with no summary model.

## Decision & Changes Applied
1. Pinned compression summarizer off ENOCH's slot onto `talos`:
   ```bash
   hermes -p chief-of-staff config set auxiliary.compression.provider talos
   hermes -p chief-of-staff config set auxiliary.compression.timeout 900
   ```

2. Updated Hermes from `v1.0.6` to `v1.0.7` (`364f6582025`) via `hermes update --force`, clearing stale `__pycache__` and restarting the `launchd` gateway (PID `55222`).
3. Verified `~/.config/tandem/proxy.env`:
   * `TANDEM_TALOS_BASE=http://127.0.0.1:18080`
   * `TANDEM_TALOS_TUNNEL=... -L 127.0.0.1:18080:100.74.216.39:8095 talos`

   Both match the live SSH tunnel; no edit required.

## Consequences
At the native 75% trigger (~196.6K tokens), the live turn is generally on `ENOCH` (>131K) while compression executes off-slot on `TALOS` with a 900s ceiling.