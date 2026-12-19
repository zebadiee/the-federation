# fed — The Federation vault CLI + TUI

One command over the plain-Markdown ICM vault (`~/Documents/the-federation/`).
Nothing is replaced: the vault stays `.md` + YAML frontmatter + `chmod 444`
WORM locks, so every leaf remains readable by Obsidian, git, and grep.

## Install (any node)

```bash
uv tool install -e ~/Documents/the-federation/_tools/fed   # macOS / Linux
export FED_VAULT=~/path/to/the-federation                  # optional override
```

## CLI

| command | what it does |
| :--- | :--- |
| `fed status` | git branch/head/dirty/behind-ahead, per-branch note counts, WORM 444 permission audit |
| `fed new <branch> <slug>` | scaffold a leaf with contract frontmatter (`branch/role/worm/status`), refuses WORM dirs |
| `fed promote <file>` | move a draft to `04-worm-ledger/decisions/YYYY-MM-DD-slug.md`, rewrite frontmatter to `worm-record/locked`, `chmod 444` |
| `fed verify` | frontmatter contract, broken `[[wikilinks]]` (code spans ignored), WORM read-only drift |
| `fed sync` | `git pull --rebase` → re-apply 444 on WORM paths (git doesn't carry the read-only bit) → push |

Exit codes are script-friendly: `0` clean, `1` findings/conflict, `2` usage.

## TUI

```bash
fed        # or: fed ui
```

Two panes: live vault tree (🔒 on `444`/`worm: true` leaves) + rendered
Markdown with a `role · status · worm` header strip.
Hotkeys: `j/k` navigate · arrows/enter select · `e` edit in `$EDITOR`
(blocked on WORM) · `p` promote selection · `v` verify · `s` sync · `q` quit.

## Rules it enforces

- WORM paths (`00-roots/`, `04-worm-ledger/`) are never edited in place;
  ledger is append-only — existing entries are never overwritten.
- `fed new` refuses to write into WORM dirs; use `fed promote` for ledger entries.
- Root `AGENTS.md` / `CONTEXT.md` boot sequence stays the authority; `fed` is a
  lens, not a gatekeeper.