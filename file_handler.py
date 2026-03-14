"""
file_handler.py
Moves and renames files based on AI classification decisions.
"""

import os
import shutil
from pathlib import Path
from rich.console import Console

console = Console()


def organize_file(source_path: str, library_root: str, classification: dict, dry_run: bool = False) -> str:
    """
    Move and rename a file based on AI classification.

    Args:
        source_path: Full path to the original file.
        library_root: Root folder of the organized library.
        classification: Dict from ai_brain.classify_file()
        dry_run: If True, only print what would happen without moving.

    Returns:
        The new file path (or simulated path if dry_run).
    """
    source = Path(source_path)
    if not source.exists():
        console.print(f"[red]✗ Source file not found: {source_path}[/red]")
        return source_path

    category = _sanitize(classification.get("category", "Unsorted"))
    subcategory = _sanitize(classification.get("subcategory", "Misc"))
    suggested_name = _sanitize(classification.get("suggested_name", source.stem))
    confidence = classification.get("confidence", 0.0)

    dest_dir = Path(library_root) / category / subcategory
    dest_filename = f"{suggested_name}{source.suffix.lower()}"
    dest_path = dest_dir / dest_filename

    # Avoid collisions
    dest_path = _resolve_collision(dest_path)

    confidence_pct = int(confidence * 100)
    console.print(f"  [cyan]→[/cyan] {category}/{subcategory}/{dest_path.name}  [dim]({confidence_pct}% confidence)[/dim]")
    console.print(f"    [dim italic]{classification.get('reasoning', '')}[/dim italic]")

    if dry_run:
        console.print(f"  [yellow][DRY RUN] Would move: {source.name} → {dest_path}[/yellow]")
        return str(dest_path)

    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(dest_path))
    console.print(f"  [green]✓ Moved successfully[/green]")

    return str(dest_path)


def _sanitize(name: str) -> str:
    """Remove characters unsafe for file/folder names."""
    import re
    name = name.strip()
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    name = re.sub(r"\s+", "_", name)
    return name[:64]  # cap length


def _resolve_collision(path: Path) -> Path:
    """If the destination already exists, append a counter."""
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    counter = 1
    while True:
        new_path = parent / f"{stem}_{counter}{suffix}"
        if not new_path.exists():
            return new_path
        counter += 1
