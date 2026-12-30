---
branch: 02-command
role: research-digest
date: '2026-12-30'
---

# LBP3 PS4 no-PSN online — research digest (Dec 30 2026)

Source: web research worker deleg_acb8a100; full transcript `~/.hermes/profiles/chief-of-staff/cache/delegation/live/deleg_acb8a100/task-0.log`.

## Key facts
- Official LBP3 PS4 servers: offline since Jan 2024, **permanently discontinued Apr 19 2025** (Sony page). No bypass plugin exists; NP-31730-4 = `SCE_NP_ERROR_SIGNED_OUT` (0x80550006) — NP-context error only, **gates online features, not story/create/offline play**.
- Community stacks **Project Lighthouse** (LBPUnion, permissive) and **Refresh/Bonsai** (AGPL, active Dec 2026) serve **PS3/Vita/RPCS3 patched clients only**; PS4 marked incompatible (no safe public client-patch method).
- Only PS4 client hook ever: LBPONLINE "pop-it sticker" memory patch (Mar–May 2026) — project dead, server closed-source, leaked client files carry RCE risk. **Never stage leaked sticker files.**
- LBP3 PS4 has no LAN/infra mode; SharePlay is PSN-gated.

## Ranked ladder for our box (14.008 + GoldHEN 2.4b19.3, LAN-only)
1. **NOW:** offline moon-population via save-bots — **XsavielX/Htos-savebot** (needs GoldHEN ≥2.4b14 + ciecie.nim pkg — satisfied), edit via Craftworld Toolkit, levels from **zaprit.fish** / maticzpl.xyz/lbpfind over the 10M dry archive (archive.org). Verify: thumbnails on moon, play offline, no NP errors. BAN surface zero (PSN never contacted).
2. Multi-household sessions: not possible on PS4 client without a server.
3. Real online LBP3 = federation-hosted Refresh/Lighthouse + **PS3/RPCS3** clients (different hardware).
4. PS4-client online: dead today; watch LBP Union R&D + LittleBigRefresh for a public PS4 patch — if it lands, DNS-redirect + self-host becomes our play.
5. PSN sign-in to reach official servers: pointless (servers gone) and the only real BAN surface. Keep PSN-blocked LAN posture.

## Decision
Pursue Rung 1 on the PS4 (vet HTOS-savebot offline first per Tier-2 vetting gate; PS4-format levels only — PS3-format ≠ PS4-format). Keep a cron/watch on LBP Union + Refresh for any PS4 client patch news.
