---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-29'
promoted-from: 02-command/output/2026-12-29-zero-press-game-launch-milestone.md
---

# MILESTONE: zero-press retail game LAUNCH achieved — LBP3 running headless (2026-12-29T21:15Z)

Operator directive lineage: "pushing the X button is archaic — the controller is just a device." Now fact end-to-end on 192.168.1.177.

## Proof (worker + COS independent verify)
- `ps4_launch_app CUSA01077` (LittleBigPlanet 3 BETA, retail-signed EU) via PS4-MCP payload on :9090 → `launch_rv = 0x6000180C` (**success rv IS the appId**) + `LncUtilSetAppFocus rv=0`.
- klog: `spawnApp` → `createApp CUSA01077` → `EXEC /app0/eboot.bin [user]` → `AppFocusChanged [NPXS20001] -> [CUSA01077]` → live save-data mounts.
- COS independent check: `/mnt/sandbox/CUSA01077_000/` listable over FTP (exists only while running). Zero new crash entries. Game left running at report time.

## Canonical zero-press pipeline (install→launch→verify)
1. FTP STOR → `/data/pkg/`
2. `ps4_install_pkg` payload (BGFT; registers app.db; ~30 s)
3. `ps4_kill_app` any foreground big app (cures the 0x80940010 switch gap)
4. `ps4_launch_app <TITLEID>` (rv=0 or rv=appId = success)
5. Verify: klog :3232 `EXEC`/`AppFocusChanged` + `/mnt/sandbox/<TID>_000/` via FTP (DDP titleid unreliable for compat-mode titles)

## Boundaries found
- **HDR-capable retail titles** (GT7 CUSA24769, COD WWII, Crew 2) refuse headless launch with `0x80A4007C` HDR_CALIBRATION until a one-time TV-side HDR calibration exists on the box — the only remaining physical interaction, per-title, one-time.
- Non-HDR retail + homebrew debug (fake-ptype) titles launch headless fine.
- **Mario Kart World (CUSA56917) is NOT installed on this console** — prior lane work assumed possible; MKW presence = MKWV homebrew ports only. Installed inventory: GT7 (117 GB), GTA V, COD WWII, The Crew 2, LBP3 BETA, Switch Galaxy Ultra, PlisskenDooM (homebrew).

## Lane implication
LANCR in-app launcher lane is superseded for install/launch automation (kernel payload does it all, signed titles included); LANCRs remain useful only as in-app queue executors (e.g., BOOT1 port harness). DL-area/LncUtil question stays closed as signature-gated per prior entry.
