"""fed — Typer + Rich CLI for The Federation vault.

Commands: status, new, promote, verify, sync. Running bare `fed`
(or `fed ui`) opens the Textual TUI. All vault logic lives in fed.vault.
"""

from __future__ import annotations

import os

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__, vault as V

app = typer.Typer(
    help=f"The Federation vault CLI v{__version__} — plain-Markdown ICM vault, "
         "WORM-locked. Bare `fed` opens the TUI.",
    no_args_is_help=False,
    add_completion=False,
)
console = Console()


def _launch_tui():
    from .tui import FedApp
    FedApp().run()


@app.callback(invoke_without_command=True)
def root(ctx: typer.Context):
    """Run the two-pane TUI when no subcommand is given."""
    if ctx.invoked_subcommand is None:
        _launch_tui()


def _require_vault():
    root = V.vault_root()
    if not root.is_dir():
        console.print(f"[red]vault not found:[/red] {root} (set $FED_VAULT to override)")
        raise typer.Exit(2)
    return root


@app.command()
def ui():
    """Two-pane Textual vault browser."""
    _launch_tui()


@app.command()
def status():
    """Vault tree, git state, and WORM permission audit."""
    root = _require_vault()
    console.print(Panel(f"[bold]The Federation[/bold] — {root}", expand=False))

    try:
        branch = V.git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
        head = V.git(root, "rev-parse", "--short", "HEAD").strip()
        dirty = V.git(root, "status", "--short").strip()
        behind_ahead = V.git(
            root, "rev-list", "--left-right", "--count", "@{upstream}...HEAD"
        ).strip().split()
        clean = "[green]clean[/green]" if not dirty else f"[yellow]{len(dirty.splitlines())} changed[/yellow]"
        console.print(
            f"git: branch [cyan]{branch}[/cyan] @ [magenta]{head}[/magenta] · {clean} · "
            f"behind/ahead {behind_ahead[0]}/{behind_ahead[1]}"
        )
    except RuntimeError as e:
        console.print(f"git: [red]{e}[/red]")

    drift = list(V.worm_mode_drift(root))
    table = Table(title="vault branches")
    table.add_column("branch", style="cyan")
    table.add_column(".md files", justify="right")
    table.add_column("WORM lock", justify="right")
    for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        rel_dir = d.relative_to(root)
        count = sum(1 for rel in V.iter_md(root) if rel.parts and rel.parts[0] == d.name)
        this_drift = [rel for rel, _ in drift if rel.parts and rel.parts[0] == d.name]
        if not V.is_worm_rel(rel_dir):
            lock = "[dim]mutable[/dim]"
        elif not this_drift:
            lock = "[green]444 OK[/green]"
        else:
            lock = f"[red]{len(this_drift)} drift[/red]"
        table.add_row(d.name, str(count), lock)
    console.print(table)

    if drift:
        console.print("[bold red]WORM permission drift:[/bold red]")
        for rel, mode in drift:
            console.print(f"  [red]DRIFT[/red] {rel.as_posix()} (mode {oct(mode)})")
        raise typer.Exit(1)
    console.print("[green]all WORM files locked 444 — OK[/green]")


@app.command()
def new(branch: str, slug: str,
        role: str = typer.Option("product", help="factory|product|catalog|worm-record"),
        dest: str = typer.Option(None, help="explicit destination path under the branch"),
        force: bool = typer.Option(False, help="overwrite if the leaf exists")):
    """Scaffold a new leaf with contract frontmatter: fed new <branch> <slug>."""
    root = _require_vault()
    try:
        rel = V.scaffold_leaf(root, branch, slug, role=role, dest=dest, force=force)
    except (FileNotFoundError, PermissionError) as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(2)
    except FileExistsError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)
    console.print(f"[green]created[/green] {rel.as_posix()}")


@app.command()
def promote(output_file: str,
            slug: str = typer.Option(None, help="override ledger filename slug")):
    """Move a draft into 04-worm-ledger/decisions/, set worm/locked, chmod 444."""
    root = _require_vault()
    try:
        rel = V.promote(root, output_file, slug=slug)
    except (FileNotFoundError, FileExistsError, PermissionError, ValueError) as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)
    console.print(f"[green]promoted →[/green] {rel.as_posix()} [dim](worm:true, locked, 444)[/dim]")


@app.command()
def verify():
    """Check frontmatter contract, wikilinks, and read-only WORM dirs."""
    root = _require_vault()
    errors, warnings = V.verify(root)
    for line in errors:
        console.print(f"[red]ERROR[/red]   {line}")
    for line in warnings:
        console.print(f"[yellow]WARN[/yellow]   {line}")
    n_md = sum(1 for _ in V.iter_md(root))
    if errors:
        console.print(f"[bold red]{n_md} files — {len(errors)} error(s), {len(warnings)} warning(s)[/bold red]")
        raise typer.Exit(1)
    console.print(f"[green]{n_md} files verified OK[/green] ({len(warnings)} warning(s))")


@app.command()
def sync():
    """git pull --rebase, re-apply chmod 444 on WORM paths, push."""
    root = _require_vault()
    try:
        out = V.git(root, "pull", "--rebase")
        console.print(f"pull --rebase: {out.strip() or 'up to date'}")
    except RuntimeError as e:
        console.print(f"[red]pull failed:[/red] {e}")
        raise typer.Exit(1)
    locked = 0
    for rel in V.iter_md(root):
        if V.is_worm_rel(rel):
            target = root / rel
            if target.stat().st_mode & 0o777 != 0o444:
                os.chmod(target, 0o444)
            locked += 1
    console.print(f"re-locked {locked} WORM file(s)")
    try:
        V.git(root, "push")
        console.print("[green]pushed[/green]")
    except RuntimeError as e:
        console.print(f"[yellow]push:[/yellow] {e}")


def main():
    app()


if __name__ == "__main__":
    main()
