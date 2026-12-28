---
branch: 04-worm-ledger
role: worm-record
worm: true
status: locked
date: '2026-12-28'
promoted-from: 02-command/output/ps4-loader-restore-outcome.md
---

# PS4 MKW probe — loader-restore outcome + b19.3 boot-lane correction (corrective)

Append-only corrective to [[2026-12-28-ps4-elfldr2-loader-regression]]. That entry's syscall-lineage audit and its loader-regression OBSERVATIONS stand; its causal attribution ("the ~20 MB ET_DYN path is broken by the LOADER, not the payload") is **not reproduced by a loader swap** and must be read as unconfirmed.

## 1. Contention forensics (what the earlier entry called "a parallel session")
The parallel console actor was identified read-only as a **`pi` coding-agent CLI session running as `atlas` on ATLAS pts/1** (SSH from ATHENA 00:18Z; log `~/.pi/agent/sessions/--home-atlas--/2026-12-28T00-18-43-261Z_01a2ba03….jsonl`; 91 elfldr2 / 167 :9090 / 272 :9021 hits). It rebuilt `elfldr2.elf` (02:50Z, 501,864 B, sha256 `736b61ea4ee6575c2147fa33248ef154433496634a3e090f9a7714157d319e90`) and re-staged it to the console at 10:26Z — i.e. it never adopted the regression finding. **Not TALOS.** Operator closed it at 10:44Z; quiescence then verified (zero port flap, no automated loop on TALOS/ATLAS, `goldhen-upgrade-watch` cron went `[SILENT]` with zero console actions).

## 2. b19.3 :9090 boot lane is falsified (correction to the restore recipe)
The recipe "boot the loader by POSTing `elfldr.elf` to :9090" does NOT auto-execute on this box:
- `POST /status` + `Content-Length` -> body staged as `/user/temp/payload.<uid>`, no execution.
- `POST /payload` (the `curl --data-binary @x.elf http://PS4:9090/payload` recipe) -> `200` + `Content-Length: 0`, no execution (proven with sealed canary `ffac108c…` on a fresh jailbreak: no spawn, no file).
- A loader POST to `/payload` was followed within minutes by total GoldHEN process death (2121/9021/9090/3232 all refused); **operator hard-reset + re-exploit at ~10:52Z** was required. Canary POSTs are safe; loader POSTs are not.
- **Only proven boot lane:** FTP `STOR` the loader ELF to `/data/payloads/` (RETR+sha256 verify) + operator launch from the TV **PayLoader LaunchPad** menu. Executed 11:07Z: `:9021` came up, banner `[elfldr.elf] Error reading HTTP payload`.

## 3. Restore outcome — loader swap does not restore the ET_DYN probe lane
Restore candidate `/tmp/elfldr.elf` sha256 `dcce7db3658d1591a38399b4ce9ba25281985db546f2c968148f80b6397dc281` (437,744 B; second byte-identical copy `/tmp/old-elfldr.elf`). Byte-identity to the 2026-12-27 21:20:41Z live loader remains **UNVERIFIED**. Under the running restored loader:
- Sealed canary (`ffac108c…`, 920 B) spawns: socket verdict `CANARY-OK`, `canary.txt` MDTM `2026-12-28T11:07:40Z` (fresh).
- POST-path size sweep with padded canary: **1/2/4/8/12/16/20 MB all send OK and spawn** — transport and spawn are NOT size-limited on the POST path.
- `vk_icd_probe_v3.bin` (`94b7aad9…`) and **pristine `vk_icd_probe_v2.bin` (`889f2e9d…`)** — the exact build that wrote `probe_out.txt` at 21:20:41Z — both leave `probe_out.txt` frozen at `2026-12-27T21:20:41Z` across 120 s/100 s watches.
- `pipe=1` push of v2: headers then **immediate socket close with 0 child bytes** = early-stage death (elfldr stage-ladder signature), not a late crash.
Conclusion: the small-payload lane is healthy and the loader receives/spawns 20 MB fine, yet the ET_DYN probe dies early under BOTH loader builds. Loader identity/state is therefore **not sufficient** to explain the regression; payload-side or post-reset console-state causes are back in scope. Unavailable evidence, flagged not glossed: `/user/temp/elfldr.log` is absent (no stage names), klog `:3232` accepts TCP and streams zero bytes.

## 4. Console state after the reset
Fresh jailbreak: `/user/temp` starts clean (staged payloads do not survive reboot), `/data/*` persists (`/data/MKWPROBE` held `probe_out.txt` at the 21:20:41Z baseline, plus `probe_v3e.elf` staged by the `pi` session at 10:36:13Z, `probe_dynamic.elf`, `probe_static.elf`). Firmware unchanged 14.00, GoldHEN 2.4b19.3. No DELE to `/system*`, no app.db writes, energy stack untouched.

## 5. Next step (not taken — Tier-1 gate)
The FPKG debug-SELF lane (create-fself + frozen-sfo recipe) was NOT started: operator gate was "stop and report if the ctor death persists after the restore", and it persisted. Decision required before any further payload rebuild or loader swap.
