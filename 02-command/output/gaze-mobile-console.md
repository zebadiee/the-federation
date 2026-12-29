---
branch: 02-command
role: product
worm: false
status: draft
date: '2026-12-22'
system: fed-0.1.0
---

# Gaze Mobile Console

**Record:** GAZE — thin fail-closed web console wiring God's Eye View (globe) + Last30Days (news) to the TALOS local LLM, mobile-first over Tailscale. Built and verified 2026-12-22.

## Deployed topology
- Host: **TALOS** (headless Linux, tailnet `100.74.216.39`).
- Bridge: `~/gaze/bridge/bridge.py` — Python 3 stdlib only (http.server + hand-rolled RFC6455 WS). Binds `127.0.0.1:8770`. systemd user unit `gaze-bridge.service`.
- Globe: `github.com/bilawalsidhu/gods-eye-view` @ `~/gaze/repos/gods-eye-view` — Vite 8; built with node:24-alpine Docker (host node is v22); `dist/` (109 MB) served by bridge at `/globe/*`, path-fenced.
- News: `github.com/mvanhorn/last30days-skill` @ `~/gaze/repos/last30days-skill` — engine invoked keyless (`--search hackernews,github,reddit --quick --json-profile raw`); raw JSON never interpolated into shell/paths; parsed `items_by_source` schema, text html-escaped.
- LLM: TALOS llama-server `100.74.216.39:8095/v1` model `TALOS-QWEN4-35B-A3B` (key from `~/.config/talos-llama/api-key`). Single global lock = one in-flight completion (single-slot safety).
- Tailscale: `tailscale serve --bg --https=443 8770` + `:8443` configured; **serve verified end-to-end on-host** — `curl https://talos.tail8a4d3.ts.net/api/health` → 200 JSON, `/globe/` → 200 over the ts.net TLS origin. **Tailnet ACL drops inbound 443/8443 to TALOS from four independent srcs** (ATHENA, ENOCH, ATLAS, HADES); host firewall clean (INPUT policy ACCEPT, no ufw). Two untagged iOS peers on tailnet (100.81.171.80, 100.75.237.119) share ATHENA's src class → same drop expected until operator adds an ACL grant. Interim desktop path: `ssh -L 8770:127.0.0.1:8770 talos` (localhost = secure context, getUserMedia OK).

## Contract (all 6 tools fail-closed before execution)
`globe_focus(lat,lon,zoom)` range-checked, bools rejected · `globe_flights(area)` allowlist+alias · `globe_cockpit(callsign)` `^[A-Z][A-Z0-9]{1,11}(-\d{1,3})?$` · `globe_satellite(name|NORAD)` charset+range, CelesTrak keyed by validated int only · `globe_overlay(mode)` exact enum · `news_briefing(region,limit)` allowlist, 1..15.

## Verification (real runs, 2026-12-22)
- `smoke_test.py`: **28/28 PASS** — 15-case injection/rejection battery (shell/path/HTML/sql strings, coord/limit ranges, bool-as-number), all endpoints, `/globe/../bridge.py` → 403 fence, LLM structured tool calls (`globe_focus` London, `globe_overlay` thermal), WebSocket broadcast received by a real connected client.
- NL end-to-end: "focus on dubai and switch to night vision" → 2 validated tool calls, state committed. "news briefing UK 5 items" → last30days engine, 5 live HN items.
- Sources live-checked: L30D engine rc=0 (HN 6 items), HN Algolia + GNews RSS reachable from TALOS; GEV dist serves (title `God's Eye View`).

## Known limits
- Overlay/focus state applies to the GAZE shell (iframe `?mode=mobile` caps layers); deeper globe-command wiring needs the `createStandaloneTools` surface (src/standalone/tools.js) — bridge protocol already carries validated `view` state over `/ws`.
- Tailnet ACL: operator to allow 443→talos for mobile devices, else console stays on `ssh -L` tunnels.

**Status: operational on TALOS:8770; smoke 28/28; remote HTTPS pending one operator ACL rule.**
