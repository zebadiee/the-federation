# 2026-12-28 — Gate violation logged: FPKG shipped to console without sandbox vetting

## The standing rule (operator directive 2026-12-27, unchanged)
Sandbox-first gate on every TV action: reproduce and root-cause the fault entirely agent-side (linked ELF + pulled FW libs, every import decoded), report a confidence number, and only then stage a fixed build and request the single TV line. Never spend a TV cycle on a build the sandbox can already predict will fail.

## What happened
In the FPKG/debug-SELF lane (pivoted to after 9 loader rebuilds, `fix1`–`fix9`) that gate was treated as payload-only. Consequently probe pkg `IV0000-MKWV00005_00-MKWVKPROBE000005.pkg` (6,619,136 B, sha256 `093804fbb9f394f5fcd458bc7ad1ea855ef5a69b53749536126acbe87ee59e70`) was FTP-staged and launched with **no confidence number, no import decode, no SELF/eboot diff**. Result: install succeeded (`/user/app/MKWV00005/`), launch crashed `CE-34878-0`, and the probe wrote **zero** output (`/data/MKWPROBE/fpkg_out.txt` absent). That failure signature is knowable offline, so the operator's console time was spent buying information that static analysis supplies for free. Three further operator cycles were lost to installer behaviour that was not known in advance (see below).

## Facts established (evidence-backed)
- The FPKG/debug-SELF **lane itself works**: LibOrbisPkg `PkgTool.Core` + debug/fake SELF (no keys), pkg installed to `/user/app/MKWV00005/` (`app.pkg`, `app.json`, `app.xml`, `app.pbm`). Packaging fingerprint matched the console-proven reference (`version_date 20161020`, `PUBTOOLVER 0x2890000`, PFS mode `0xD`), and `pkg_extract` proved the embedded `eboot.bin` byte-identical to the build.
- Failure class: crash with **zero output lines** ⇒ load / import / crt-init fault or a non-writable output path — not a runtime-logic bug. An app may not be permitted to write payload-era paths such as `/data/...`.
- Installer behaviour (FPKG-i+ / Package Installer): the list scans internal `/user/data/pkg/`; it displays plainly-named pkgs and hides retail-style `IV0000-…_00-…` names; it caches its scan (stale counts until quit + `Scan`); duplicate pkgs sharing a content ID produce "Installation failed, PKG kept"; destination must be HDD/console storage, not `All`.
- Cleanup performed on operator instruction: the three `MKWV00005` pkg copies (2× `/user/data/pkg/`, 1× `/mnt/usb0/PKGS/`) were deleted; the installed `/user/app/MKWV00005/` was left intact; a byte-verified rebuild copy remains on ATLAS.

## START POINT (binding for all future PS4 work)
**PKG VET GATE — a pkg is vetted BEFORE any FTP STOR.** No `.pkg`/`.fpkg` is pushed to the console (`/user/data/pkg/`, `/mnt/usb0/PKGS/`, or the :8081 http lane) until an agent-side vetting report exists containing, in order:
1. `pkg_extract` of the build → `eboot.bin` byte-identical to the linked ELF (packaging integrity).
2. Diff of that `eboot.bin` against (a) the previously **launch-validated** reference eboot from this console and (b) the last eboot that failed, with the differences named.
3. Every `NEEDED` library and every imported symbol resolved against SDK/FW stubs (`/opt/pacbrew/ps4/openorbis`, `~/sdk-nxg`), checked against real pulled bytes (`file_off = vma + 0x4000`).
4. Program-header / page-permission walk of the ELF (per-page merged prot) and confirmation that the probe's **output path is writable by an app sandbox**, with the header/doc evidence cited.
5. A single **confidence number** that the app will reach its first file write. **Threshold: ≥ 80%.** Below threshold: do not stage; state what evidence would clear it.
6. Only at/above threshold: one FTP STOR under a plain readable name, one content ID (never two pkgs with the same content ID in one folder), then LIST + RETR + sha256 MATCH, then **one** operator line (install → launch, destination HDD).

## next_exact_step
Worker `sa-0-4d5c4eff` runs the offline Probe5 post-mortem (RETR `/user/app/MKWV00005/app.pkg` → extract → diff vs the Dec-27 launch-validated eboot → resolve imports) and issues the vetting report for Probe6/Probe7. Nothing stages until that report clears 80%.
