# LBP3 PS4 Offline Moon-Population — Tier-2 Offline Vetting Report
Date: 2026-12-30 · Console target: PS4 14.008 + GoldHEN 2.4b19.3 · **No console contact; vetting only.**
Repos cloned to `~/.hermes/profiles/chief-of-staff/cache/scratch/htos-vet/` (Htos-savebot, cecie.nim [hzhreal], cecie-upstream [Team-Alua], LBPSearch, lbp_archive_dl, ennuo-toolkit).

---

## 1. Architecture enumeration (corrects the task's framing)

**Htos-savebot (HTOS) is NOT Nim and does NOT run on the console.** It is a GPL-3.0 **Python 3.12 Discord bot** (PC-side). The Nim component is **cecie.nim**, a GPL-3 **homebrew PKG that runs on the PS4** (the code-exec component). Pipeline:

```
[PS4 JB: cecie.nim PKG]  <--TCP JSON :8080-->  [PC: HTOS bot]  <--FTP :2121-->  [PS4 GoldHEN FTP server]
     (keystone crypto, pfs mount)                 (orchestration)                 (file staging)
```

### Htos-savebot (XsavielX/Htos-savebot; GPL-3.0; pushed 2024-12-12; 1 star)
- Runtime: PC, `pip install -r requirements.txt && python bot.py` (py-cord, aioftp, pycryptodome, psnawp, aiogoogle, …).
- Execution locus: **PC only**. No PS4 binaries in repo.
- Network calls in source (complete grep; zero `subprocess/eval/exec/pickle/os.system/base64 blobs`):
  - Discord (py-cord), Google Drive (aiogoogle), PSN API via NPSSO (`constants.py:86` sony ssocookie) w/ fallback `psn.flipscreen.games` (`utils/helpers.py:360`), version check `api.github.com/repos/XsavielX/Htos-savebot/releases/latest` (`utils/workspace.py:489`) — **print-only, no self-update**.
- Console interaction: FTP stream upload/download (`network/ftp_functions.py:62–80`), cleanup deletes of its own uploads (`:210–240, :392–398`); cecie socket protocol `network/socket_functions.py:51–118`: `rtDumpSave`, `rtUpdateSave`, `rtKeySet`, `rtCreateSave`, `rtDecryptSealedKey`.
- Writes on console: only its configured paths `/data/saves` (upload) and `/data/mount` — README warns "these paths will get deleted and remade". **Never touches `/user/home` savedata.**
- I/O format: PS4 "save pair" = save folder + `.bin` sealed-key (standard orbis save; LBP3 has no second-layer game crypto — LBP3 is absent from its per-game crypto table, so plain decrypt/resign applies).
- **No LBP3 level conversion support** (game table: BL3, GTA V, RDR2, etc. only).
- Supply-chain notes: `.pyc` files committed repo-wide (53); 6 stale vs `.py` (size-header mismatch → CPython recompiles from `.py`; header-integrity checked with script, no hash-mode pyc, no hidden code). Committed runtime artifacts `account_ids.db`, `valid_threads.db`; `logs/HTOS.log` empty; `.env` template empty (no leaked secrets).

### cecie.nim (hzhreal fork of Team-Alua/cecie.nim; GPL-3.0; = "the cecie.nim pkg")
- Runs **on the PS4** as installed PKG (release v3.00 = `IV0000-HTOS00001_00-SAVEDATA00000000.pkg`, 6.6 MB). Requires GoldHEN ≥ 2.4b14 → OK on 2.4b19.3.
- `src/main.nim`: raw privilege ops — `setuid(0)`, sonyCred bit `0x40_00…`, `sceProcType` patch, mknod of `pfsctldev/lvdctl/sbl_srv`; then a **TCP socket server with NO authentication** (`bindAddr(SERVER_PORT)` → `recvLine` → `parseRequest` → `handleCmd`), listening on all interfaces.
- Crypto/save ops: `src/savedata.nim:25,116–136` dlsym `sceFsMountSaveData`/`sceFsUmountSaveData` (keystone-based pfs mount); raw syscalls inline asm (`src/syscalls.nim`). Commands: dump(=decrypt) `src/commands/dump_save.nim`, update(=encrypt), resign, create_save, decrypt_sealed_key, upload_file/download_file/list_files, cleanup.
- Config `/data/cecie/config.ini` (`saveDirectory=/data/saves`, `port=1234`; HTOS uses 8080). Writes confined to its `/data/...` workspace.
- No outbound network from console (listen-only socket; verified by grep — only `asyncnet` bind/accept).
- Fork delta vs Team-Alua upstream: `create_save`, `decrypt_sealed_key` + logger/robustness (`diff src/commands.nim` shows only those additions).
- Build: OpenOrbis PS4Toolchain + ps4nim on Linux (`nim build_pkg src/main`, `config.nims`).

### Craftworld Toolkit (ennuo/toolkit; MIT; Java/Maven)
- Local desktop app; **no network calls** in cwlib core (13 `http://` hits are javadoc comments in DDSReader/Bytes/etc.).
- Explicit PS4/Orbis save support: `lib/cwlib/.../types/archives/SaveArchive.java:59` ("PS4/Vita archives have some values written"), `:188–189` (PS4 hashed local User IDs); `GameShader.LBP3_PS4` revision `0x393` (`enums/GameShader.java:17`). Save editor edits LBP3 bigprofile (levels/items; forks' README: "add/remove/edit levels"). Community-confirmed workflow (r/littlebigplanet): decrypt save → add levels via Craftworld Toolkit → re-encrypt.

### zaprit.fish (Zaprit/LBPSearch, Go; + uhwot/lbp_archive_dl, Rust, MIT)
- Live probed 2026-12-30: `/slot/43002422` → 200, `/search?s=…` → 200, **`/dl_archive/43002422` → signed Backblaze B2 URL `levels/43002422.zip`** (server-side runs `archive_dl bkp <id>` and zips it — `LBPSearch/pkg/website_old/download_archive.go:50` `exec.Command(dlCommandPath,"bkp",id)`).
- Raw archive access derivable: `https://archive.org/download/dry23r<H>/dry<HH>.zip/<HH>%2F<rootLevelHash>` (`LBPSearch/pkg/website_old/handlers.go:299`).
- `lbp_archive_dl` output = **PS3-style game backup folder**: ICON0.PNG, PARAM.SFO, `--lbp3` format flag, PARAM.PFD (`src/main.rs:19,107,151–158`) — PS3 container; PS4 delivery gap handled by resign/createsave pipeline.
- **maticzpl.xyz/lbpfind**: no public source found; community reports flaky downloads; treat as discovery front-end only (exposes level `Hash` + `Id` you can feed to zaprit/archive.org).

---

## 2. Risk verdicts (evidence = file:line above)

| Component | Verdict | Confidence | Why |
|---|---|---|---|
| **cecie.nim (console PKG)** | **CAUTION** (conditional pass) | 85% | Full GPL source reviewable; no exfil; but inherently `setuid(0)` + sonyCred + raw syscalls + **unauthenticated LAN socket**. Constraints: build pkg from pinned source (not prebuilt binary), isolated LAN while running, quit app after transfer, writes confined to /data. |
| **Htos-savebot (Discord bot)** | **CAUTION** | 88% | Code clean (zero exec/eval/subprocess; no hidden endpoints; pyc integrity verified). But: demands NPSSO credential, Discord+GDrive surface, unmaintained (Dec-2024), committed DB artifacts. **Not needed**: its console logic is 5 JSON socket commands — replace with a ~60-line local client (protocol in `socket_functions.py`). |
| **Craftworld Toolkit (ennuo/toolkit)** | **SAFE** | 90% | MIT, fully local, no network in core; PS4-aware save handling is first-party. Residual risk is data-level: 512 MB bigprofile edit → corruption possible → mandatory backup. |
| **zaprit.fish / lbp_archive_dl** | **SAFE (fetch)** | 95% | MIT Rust + live-verified endpoints; public archive (archive.org + B2). Licensing caveat: archive is a community dump of Sony-hosted uploads — personal-use only. |
| **lbpfind (maticzpl.xyz)** | **CAUTION** | 70% | No source, unverified fetch path. Use for discovery only. |
| **PS4 level-backup save layout** | **OPEN ITEM** | — | PS4-format "Level Backup" savedata layout not verified in any reviewed source. Mitigation: derive it from a self-made in-game backup before trusting converters. |

**Gate result: CONDITIONAL GO for staging** (overall architecture confidence ~87% ≥ 80%) **if**: self-built cecie pkg, isolated-LAN rule, HTOS Discord layer replaced by local socket client, backups-before-any-write, delivery via USB import (console-side write) rather than FTP-write to savedata.

---

## 3. Staging plan (if gate approved; nothing executed)

**A. Build cecie PKG on a Linux federation node (ATHENA can't run OpenOrbis toolchain natively):**
```bash
ssh <linux-node>
git clone https://github.com/hzhreal/cecie.nim && cd cecie.nim
git checkout 1d1b780   # pinned == v3.00 release parity
git submodule update --init   # ps4-libjbc @4dd1871
export OO_PS4_TOOLCHAIN=/path/OpenOrbis/PS4Toolchain   # + ps4nim (Team-Alua)
nim build_pkg src/main   # produces pkg/IV0000-...pkg
sha256sum *.pkg
```
**B. PC side — skip HTOS bot; local client** implementing `socket_functions.py` protocol (JSON one-liner requests: `rtDumpSave`, `rtUpdateSave`, `rtKeySet`, `rtCreateSave`). Only needed PyPI: stdlib socket/json + any FTP lib.
**C. Console setup stage (deferred):** install self-built pkg via GoldHEN; FTP `config.ini` → `/data/cecie/config.ini` (`saveDirectory=/data/saves`, `port=8080`); console on isolated VLAN; quit cecie after.
**D. Save extraction (read-only FTP):** account dir `/user/home/<accountId>/savedata/`; LBP3 title dirs `CUSA00473` (US)/`CUSA00063` (EU) — enumerate actual save folders with `ls`. Pull each save folder **plus its `.bin` sealed key**; `sha256sum -c` record; **two untouched backups** (PC + USB) before any processing.
**E. Dry-run ladder (never write console without backup):**
1. FTP-pull profile + adventure saves → hashes.
2. cecie `rtKeySet` + decrypt a **non-critical 15 MB save** (adventure/progress) → toolkit view-only.
3. Round-trip re-encrypt that small save → USB import → verify in game.
4. Only then bigprofile edit (add ≤1 level via toolkit) with fresh backup; profile last.
**F. Delivery path (recommended):** FAT32/exFAT USB in PS4 layout `PS4/SAVEDATA/<accountId>/<titleId>/...` → console **Settings → Application Saved Data Management → Copy from USB Storage Device** (console performs the write; savedata DB stays consistent). FTP-writes into `/user/home/.../savedata` are possible under GoldHEN but skipped as primary because they bypass DB registration.

---

## 4. Level-source plan (~20 PS4-native LBP3 levels)

1. **Discover/filter**: `GET https://zaprit.fish/search?s=<query>&page=N` → open `/slot/<id>`; keep only slots whose info shows **"Uploaded in: LittleBigPlanet 3 PS4/PS5"** (PS4-native). lbpfind as secondary finder (gives rootLevel `Hash` + `Id`).
2. **Fetch**: `GET https://zaprit.fish/dl_archive/<slotId>` → follow signed B2 link → `levels/<slotId>.zip` (verified working). ~20 sequential requests, 2–5 s spacing. Zip = game level-backup contents (icon, sfo, save archive).
3. **Self-hosted alternative**: build `lbp_archive_dl` (cargo, MIT), fetch `dry.db` from `archive.org/download/dry23db` (2.5 GB), run `archive_dl bkp <id> --lbp3`; resources pulled from Bonsai CDN `lbp.lbpbonsai.com`. Raw level file spot-check: `archive.org/download/dry23r<H>/dry<HH>.zip/HH%2F<hash>`.
4. **Convert to PS4**: open item — the PS4-level-backup save layout must be reverse-derived once from a self-made on-console backup (in-game backup of a story level → FTP pull → cecie decrypt → inspect), then generate 20 saves with cecie `rtCreateSave` (blocks sized to fit) or toolkit save-export, and stage via plan F. Do **not** use unvetted third-party savebots (ProtoBuffers) for the conversion until separately vetted.
