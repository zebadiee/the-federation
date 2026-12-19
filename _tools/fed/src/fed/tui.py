"""fed ui — two-pane Textual vault browser.

Left: live vault tree (lock marker on 444 / worm:true leaves).
Right: rendered Markdown + compact frontmatter header.
Hotkeys: j/k navigate, e edit (blocked on WORM), p promote, v verify,
s sync, q quit. Arrow keys work too.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Markdown, Static, Tree

from . import vault as V


def _worm_leaf(root: Path, rel: Path) -> bool:
    """True if the file is WORM by path or by frontmatter flag."""
    if V.is_worm_rel(rel):
        return True
    try:
        fm, _ = V.read_frontmatter((root / rel).read_text(encoding="utf-8"))
    except OSError:
        return False
    return isinstance(fm, dict) and str(fm.get("worm", "")).lower() == "true"


class FrontMatterBar(Static):
    """Compact header strip: role / status / worm for the selected leaf."""


class FedApp(App):
    TITLE = "The Federation"
    CSS = """
    Horizontal {
        height: 1fr;
    }
    #tree {
        width: 32%;
        min-width: 30;
        border-right: solid $primary;
    }
    #right {
        width: 1fr;
    }
    #fmbar {
        height: auto;
        background: $panel;
        color: $text;
        padding: 0 1;
    }
    #md {
        height: 1fr;
    }
    """
    BINDINGS = [
        Binding("j", "cursor_down", "down"),
        Binding("k", "cursor_up", "up"),
        Binding("e", "edit_leaf", "edit", priority=True),
        Binding("p", "promote_leaf", "promote", priority=True),
        Binding("v", "verify", "verify"),
        Binding("s", "sync", "sync"),
        Binding("q", "quit", "quit"),
    ]

    def __init__(self):
        super().__init__()
        self.root_dir = V.vault_root()
        self.selected: Path | None = None  # vault-relative

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Horizontal():
            yield Tree("The Federation", id="tree")
            with Vertical(id="right"):
                yield FrontMatterBar("(select a leaf)", id="fmbar")
                yield Markdown("", id="md")
        yield Footer()

    def on_mount(self) -> None:
        tree = self.query_one("#tree", Tree)
        self._populate(tree)
        tree.focus()

    def _populate(self, tree: Tree) -> None:
        tree.root.expand_all()
        top = sorted(p for p in self.root_dir.iterdir()
                     if p.is_dir() and not p.name.startswith(".")
                     and p.name != "_tools")
        for d in top:
            dirnode = tree.root.add(d.name, data=("dir", d))
            dirnode.allow_expand = True
            for f in sorted(d.rglob("*.md")):
                if ".git" in f.parts:
                    continue
                rel = f.relative_to(self.root_dir)
                mark = "\u2009\U0001f512" if _worm_leaf(self.root_dir, rel) else ""
                dirnode.add_leaf(f"{f.name}{mark}", data=("file", f))
        for f in sorted(self.root_dir.glob("*.md")):
            tree.root.add_leaf(f.name, data=("file", f))

    # --- selection ----------------------------------------------------------

    def on_tree_node_selected(self, event: Tree.NodeSelected) -> None:
        self._on_node(event)

    def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        # j/k cursor movement keeps the preview live
        self._on_node(event)

    def _on_node(self, event) -> None:
        data = getattr(event.node, "data", None)
        if not data or data[0] != "file":
            return
        fp: Path = data[1]
        rel = fp.relative_to(self.root_dir)
        self.selected = rel
        self._show(fp, rel)

    def _show(self, fp: Path, rel: Path) -> None:
        try:
            text = fp.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            self.notify(f"cannot read {rel}: {e}", severity="error")
            return
        fm, body = V.read_frontmatter(text)
        bar = self.query_one("#fmbar", FrontMatterBar)
        if isinstance(fm, dict) and fm:
            bits = [f"[b]{rel.as_posix()}[/b]"]
            for k in ("role", "status", "worm"):
                if k in fm:
                    bits.append(f"{k}=[cyan]{fm[k]}[/cyan]")
            bar.update(" · ".join(bits))
        else:
            bar.update(f"[b]{rel.as_posix()}[/b] · [yellow]no frontmatter[/yellow]")
        self.query_one("#md", Markdown).update(text)

    # --- actions --------------------------------------------------------------

    def _selected_file(self) -> Path | None:
        return self.selected

    def action_edit_leaf(self) -> None:
        rel = self._selected_file()
        if rel is None:
            self.notify("nothing selected", severity="warning")
            return
        if _worm_leaf(self.root_dir, rel):
            self.notify(f"WORM-locked: {rel} (human override required)", severity="error")
            return
        editor = os.environ.get("EDITOR") or "vi"
        with self.app.suspend():
            subprocess.call([editor, str(self.root_dir / rel)])
        self._show(self.root_dir / rel, rel)

    def action_promote_leaf(self) -> None:
        rel = self._selected_file()
        if rel is None:
            self.notify("nothing selected", severity="warning")
            return
        try:
            newrel = V.promote(self.root_dir, rel)
        except Exception as e:
            self.notify(f"promote blocked: {e}", severity="error")
            return
        self.notify(f"promoted → {newrel}", severity="information")
        self.selected = None
        tree = self.query_one("#tree", Tree)
        tree.root.remove_children()
        self._populate(tree)

    def action_verify(self) -> None:
        errors, warnings = V.verify(self.root_dir)
        if not errors and not warnings:
            self.notify("verify: clean", severity="information")
        else:
            self.notify(f"verify: {len(errors)} error(s), {len(warnings)} warning(s) — see CLI for detail",
                        severity="error" if errors else "warning")

    def action_sync(self) -> None:
        try:
            out = V.git(self.root_dir, "pull", "--rebase")
            locked = 0
            for rel in V.iter_md(self.root_dir):
                if V.is_worm_rel(rel):
                    target = self.root_dir / rel
                    if target.stat().st_mode & 0o777 != 0o444:
                        os.chmod(target, 0o444)
                    locked += 1
            V.git(self.root_dir, "push")
            self.notify(f"sync: {out.strip() or 'up to date'} · {locked} re-locked", severity="information")
        except RuntimeError as e:
            self.notify(f"sync failed: {e}", severity="error")


if __name__ == "__main__":
    FedApp().run()
