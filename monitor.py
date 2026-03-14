"""
monitor.py
Watchdog-based filesystem event monitoring.
Detects new files dropped into the watch folder and triggers the pipeline.
"""

import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent
from rich.console import Console

console = Console()

# Ignore temporary/system files
IGNORED_EXTENSIONS = {".tmp", ".crdownload", ".part", ".ds_store", ".swp", ""}
IGNORED_PREFIXES = {".", "~"}


class LibrarianEventHandler(FileSystemEventHandler):
    """
    Handles file system events. On new file creation, calls the pipeline callback.
    """

    def __init__(self, pipeline_callback, min_size_kb: float = 1.0):
        super().__init__()
        self.pipeline_callback = pipeline_callback
        self.min_size_kb = min_size_kb
        self._seen = set()  # deduplicate rapid events

    def on_created(self, event: FileCreatedEvent):
        if event.is_directory:
            return
        path = Path(event.src_path)
        self._handle_new_file(path)

    def on_moved(self, event):
        """Also handle files moved into the watch folder."""
        if event.is_directory:
            return
        path = Path(event.dest_path)
        self._handle_new_file(path)

    def _handle_new_file(self, path: Path):
        if path in self._seen:
            return
        if path.name.startswith(tuple(IGNORED_PREFIXES)):
            return
        if path.suffix.lower() in IGNORED_EXTENSIONS:
            return

        # Wait briefly for the file to finish writing
        time.sleep(1.5)

        if not path.exists():
            return

        size_kb = path.stat().st_size / 1024
        if size_kb < self.min_size_kb:
            console.print(f"[dim]Skipping tiny file ({size_kb:.1f} KB): {path.name}[/dim]")
            return

        self._seen.add(path)
        console.print(f"\n[bold blue]📂 New file detected:[/bold blue] {path.name}  [dim]({size_kb:.1f} KB)[/dim]")
        self.pipeline_callback(str(path))


def start_watcher(watch_dir: str, pipeline_callback, min_size_kb: float = 1.0) -> Observer:
    """
    Start the filesystem observer on watch_dir.
    Returns the Observer so the caller can stop it.
    """
    watch_path = Path(watch_dir)
    watch_path.mkdir(parents=True, exist_ok=True)

    handler = LibrarianEventHandler(pipeline_callback, min_size_kb=min_size_kb)
    observer = Observer()
    observer.schedule(handler, str(watch_path), recursive=False)
    observer.start()
    console.print(f"[bold green]👁  Watching:[/bold green] {watch_path.resolve()}")
    return observer
