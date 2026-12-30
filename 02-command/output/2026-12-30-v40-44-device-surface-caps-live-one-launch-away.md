# WORM: device+surface+caps WORKING on console (1920x1080) — one launch from first pixel; VideoOut-ENOENT fix (v44) installed, awaiting console

Date: 2026-12-30. deleg_7e3be0bf (84 calls; MKWV00040–44). Refines fee2eec.

## Cracks verified by receipts (×3 RETR each)
- v40: apiVersion 1.1 restored dispatch (dtbl slot 0x1235c40). Root cause of PD NULL-slot: archive member meson-generated vk_physical_device_properties.c.o NEVER LINKED (weak-only refs) → force-linked in v41.
- v41: **`gnminfo ok vendor=1002 id=9920`** (ATI Liverpool) + **`queue fam=0 n=1`** — GetProperties + QueueFamilyProperties execute on console.
- v42 (WSI delegation bypass, straight to ICD): **`vk_device rc=0`, `surface rc=0`, `caps rc=0 1920x1080 min=2 max=3`** — real device, real surface, real capabilities on console.
- v43 modwrap regression (exact strcmp broke GnmDriver reroute → physdevs=0) → v44 strstr generalized modwrap: GNM semantics restored + VideoOut/SystemService LoadStartModule reroute to sysmod-preloaded resident handles.

## Remaining gate (fix already installed)
`libSceVideoOut.sprx` LoadStartModule ENOENT (0x80020002) — v44 reroute fixes it. v44 pkg sha 8ce8d835… uploaded sha-verified + install accepted. Launch never ran: console went fully offline (9090/2121/3232/8080 closed, ping loss, ARP incomplete — likely VSH crash/reboot in kill/launch cycle; GoldHEN RAM-only so payload gone). WOL ×2 no wake.

## Resume protocol (one step)
Console back + operator re-runs HEN (WebKitty/afterglow) → `mcp.sh kill && launch MKWV00044` → RETR mkw_boot44.txt. Watcher armed on ATLAS (pid 302246 → ~/mkw_ftp_revive.log `FTP-UP`). v18 chain scripts ready.

## Ladder state
exec ✓ heap ✓ dmem ✓ gamefn ✓ sysmod ✓ GNM ✓ vkInstance=0 ✓ physdevs=1 ✓ props/queues ✓ device rc=0 ✓ surface ✓ caps 1920x1080 ✓ → [VideoOut register (v44 fix)] → flip1 (PENDING — closest to pixels ever).

## Operator task
Re-run jailbreak at TV (WebKitty) so GoldHEN FTP/BinLoader return. Titles 27–39 untouched.
