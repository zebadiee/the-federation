"""Shared vault logic for fed — resolution, WORM rules, frontmatter, git.

The vault is plain Markdown + YAML frontmatter with chmod-444 WORM locks.
Root resolution: $FED_VAULT env var wins, else ~/Documents/the-federation.
"""

from __future__ import annotations

import datetime as _dt
import os
import re
import subprocess
from pathlib import Path

import yaml

__version__ = "0.1.0"

# WORM-protected top-level dirs (00-roots read-only, 04-worm-ledger append-only)
WORM_DIRS = ("00-roots", "04-worm-ledger")

# Frontmatter contract from 00-roots/worm-policy.md
FM_KEYS = ("branch", "role", "worm", "status")
VALID_ROLES = {"factory", "product", "catalog", "worm-record"}
VALID_STATUS = {"draft", "review", "locked"}
# Vault's own convention for live CONTEXT.md catalogs
OBSERVED_STATUS = VALID_STATUS | {"active"}

INVALID_FM = object()  # sentinel: frontmatter block present but unparseable


def vault_root() -> Path:
    env = os.environ.get("FED_VAULT")
    if env:
        return Path(env).expanduser().resolve()
    return Path.home() / "Documents" / "the-federation"


def is_worm_rel(rel: Path) -> bool:
    return bool(rel.parts) and rel.parts[0] in WORM_DIRS


def iter_md(root: Path):
    """Every .md in the vault as vault-relative Paths (tool/internals skipped)."""
    skip = {".git", ".venv", "node_modules", "_tools"}
    for p in sorted(root.rglob("*.md")):
        if skip & set(p.parts):
            continue
        yield p.relative_to(root)


def read_frontmatter(text: str):
    """Return (fm_dict_or_SENTINEL, body). ({}, text) means no frontmatter block."""
    if not text.lstrip().startswith("---"):
        return {}, text
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*\r?\n?", text, re.DOTALL)
    if not m:
        return {}, text
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return INVALID_FM, text[m.end():]
    if not isinstance(fm, dict):
        return INVALID_FM, text[m.end():]
    return fm, text[m.end():]


def worm_mode_drift(root: Path):
    """Yield (rel, mode) for WORM files not exactly 444."""
    for rel in iter_md(root):
        if is_worm_rel(rel):
            mode = (root / rel).stat().st_mode & 0o777
            if mode != 0o444:
                yield rel, mode


def find_wikilinks(root: Path):
    """Yield (rel, target) for [[wikilinks]] unresolvable to a vault .md."""
    stems = {p.stem for p in iter_md(root)}
    for rel in iter_md(root):
        text = (root / rel).read_text(encoding="utf-8", errors="replace")
        # don't flag wikilink SYNTAX EXAMPLES inside code fences/spans
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", "", text)
        for m in re.finditer(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]", text):
            target = m.group(1).strip()
            if target and target not in stems:
                yield rel, target


def git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args],
                       capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"git {' '.join(args)} failed")
    return r.stdout


# --- mutations ---------------------------------------------------------------

def scaffold_leaf(root: Path, branch: str, slug: str, role: str = "product",
                  dest: str | None = None, force: bool = False) -> Path:
    """Create a new leaf with contract frontmatter. Returns vault-relative path."""
    branch_dir = root / branch
    if not branch_dir.is_dir():
        raise FileNotFoundError(f"branch folder '{branch}' does not exist")
    if dest:
        out = branch_dir / dest
    else:
        out_dir = branch_dir / "output" if (branch_dir / "output").is_dir() else branch_dir
        out = out_dir / f"{slug}.md"
    rel = out.relative_to(root)
    if out.exists() and not force:
        raise FileExistsError(f"{rel} exists (use --force)")
    if is_worm_rel(rel):
        raise PermissionError(f"{rel} is under a WORM dir — use `fed promote`")

    today = _dt.date.today().isoformat()
    fm = {
        "branch": branch,
        "role": role,
        "worm": False,
        "status": "draft",
        "date": today,
        "system": f"fed-{__version__}",
    }
    body = f"# {slug.replace('-', ' ').title()}\n"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_render(fm, body), encoding="utf-8")
    return rel


def promote(root: Path, src: str | Path, slug: str | None = None) -> Path:
    """Move a finalized draft into 04-worm-ledger/decisions/, lock it 444."""
    src = Path(src)
    if not src.is_absolute():
        src = root / src
    src = src.resolve()
    if not src.is_file():
        raise FileNotFoundError(str(src))
    try:
        rel_src = src.relative_to(root)
    except ValueError:
        raise ValueError("output file is outside the vault")
    if is_worm_rel(rel_src):
        raise PermissionError(f"{rel_src} is already WORM-protected")

    text = src.read_text(encoding="utf-8")
    _fm, body = read_frontmatter(text)

    today = _dt.date.today().isoformat()
    slug = slug or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", src.stem)
    dest_dir = root / "04-worm-ledger" / "decisions"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{today}-{slug}.md"
    if dest.exists():
        raise FileExistsError(f"ledger already has {dest.name} (append-only)")

    fm = {
        "branch": "04-worm-ledger",
        "role": "worm-record",
        "worm": True,
        "status": "locked",
        "date": today,
        "promoted-from": str(rel_src),
    }
    dest.write_text(_render(fm, body), encoding="utf-8")
    os.chmod(dest, 0o444)
    src.unlink()  # plan semantics: promote MOVES the draft
    return dest.relative_to(root)


def _render(fm: dict, body: str) -> str:
    head = yaml.safe_dump(fm, sort_keys=False, default_flow_style=False).strip()
    return f"---\n{head}\n---\n\n{body.lstrip()}"


def verify(root: Path):
    """Return (errors, warnings) as lists of human-readable lines."""
    errors: list[str] = []
    warnings: list[str] = []
    for rel in iter_md(root):
        name = rel.as_posix()
        if name == "AGENTS.md":  # agent instruction file, not a note
            continue
        text = (root / rel).read_text(encoding="utf-8", errors="replace")
        fm, _body = read_frontmatter(text)
        if fm is INVALID_FM:
            errors.append(f"{name}: frontmatter is unparseable YAML")
            continue
        if not fm:
            errors.append(f"{name}: missing frontmatter block")
            continue
        missing = [k for k in FM_KEYS if k not in fm]
        if missing:
            errors.append(f"{name}: frontmatter missing keys {missing}")
        if "role" in fm and fm["role"] not in VALID_ROLES:
            warnings.append(f"{name}: role '{fm['role']}' not in {sorted(VALID_ROLES)}")
        if "status" in fm and str(fm["status"]) not in OBSERVED_STATUS:
            warnings.append(f"{name}: status '{fm['status']}' not in {sorted(VALID_STATUS)}")
        if "worm" in fm and str(fm["worm"]).lower() not in ("true", "false"):
            errors.append(f"{name}: worm flag must be true/false, got '{fm['worm']}'")
    for rel, mode in worm_mode_drift(root):
        errors.append(f"{rel.as_posix()}: WORM file mode {oct(mode)}, expected 444")
    for rel, target in find_wikilinks(root):
        warnings.append(f"{rel.as_posix()}: broken wikilink [[{target}]]")
    return errors, warnings
