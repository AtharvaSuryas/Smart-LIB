"""
main.py
Entry point for the Smart Digital Librarian.
Starts the watchdog monitor and connects all components.

Usage:
    python src/main.py [--watch ./inbox] [--library ./library] [--model llama3] [--dry-run]
"""

import argparse
import time
import signal
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from monitor import start_watcher
from document_parser import extract_text
from ai_brain import classify_file
from file_handler import organize_file

console = Console()

BANNER = """
  ███████╗███╗   ███╗ █████╗ ██████╗ ████████╗    ██╗     ██╗██████╗ 
  ██╔════╝████╗ ████║██╔══██╗██╔══██╗╚══██╔══╝    ██║     ██║██╔══██╗
  ███████╗██╔████╔██║███████║██████╔╝   ██║       ██║     ██║██████╔╝
  ╚════██║██║╚██╔╝██║██╔══██║██╔══██╗   ██║       ██║     ██║██╔══██╗
  ███████║██║ ╚═╝ ██║██║  ██║██║  ██║   ██║       ███████╗██║██████╔╝
  ╚══════╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝       ╚══════╝╚═╝╚═════╝ 
"""


def parse_args():
    parser = argparse.ArgumentParser(description="Smart Digital Librarian — AI-powered file organizer")
    parser.add_argument("--watch", default="./inbox", help="Folder to monitor for new files (default: ./inbox)")
    parser.add_argument("--library", default="./library", help="Root folder for organized output (default: ./library)")
    parser.add_argument("--model", default="llama3", help="Ollama model to use (default: llama3)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without actually moving files")
    parser.add_argument("--min-size", type=float, default=1.0, help="Minimum file size in KB to process (default: 1.0)")
    return parser.parse_args()


def run_pipeline(file_path: str, library_root: str, model: str, dry_run: bool):
    """Full pipeline: parse → classify → organize."""
    console.rule("[bold]Processing Pipeline[/bold]")

    # Step 1: Extract text & metadata
    console.print("[dim]Step 1/3 — Extracting content...[/dim]")
    meta = extract_text(file_path)
    console.print(f"  Parsed [bold]{meta['filename']}[/bold]  ({meta['size_kb']} KB, {meta['page_count']} page(s))")

    # Step 2: AI classification
    console.print("[dim]Step 2/3 — Asking AI brain...[/dim]")
    classification = classify_file(meta, model=model)
    console.print(f"  Decision: [bold magenta]{classification['category']} / {classification['subcategory']}[/bold magenta]")

    # Step 3: Move & rename
    console.print("[dim]Step 3/3 — Organizing file...[/dim]")
    new_path = organize_file(file_path, library_root, classification, dry_run=dry_run)

    console.print(f"\n[bold green]✓ Done[/bold green] → {new_path}\n")


def main():
    args = parse_args()

    console.print(Text(BANNER, style="bold cyan"))
    console.print(Panel.fit(
        f"[bold]Watch folder:[/bold]  {Path(args.watch).resolve()}\n"
        f"[bold]Library root:[/bold]  {Path(args.library).resolve()}\n"
        f"[bold]AI Model:[/bold]      {args.model}  (via Ollama)\n"
        f"[bold]Dry run:[/bold]       {'YES — no files will be moved' if args.dry_run else 'NO — files will be moved'}",
        title="[bold blue]Smart Digital Librarian[/bold blue]",
        border_style="blue",
    ))

    if args.dry_run:
        console.print("[yellow]⚠ DRY RUN MODE — files will not actually be moved.[/yellow]\n")

    def pipeline_callback(file_path: str):
        try:
            run_pipeline(file_path, args.library, args.model, args.dry_run)
        except Exception as e:
            console.print(f"[red]✗ Pipeline error: {e}[/red]")

    observer = start_watcher(args.watch, pipeline_callback, min_size_kb=args.min_size)

    console.print("\n[bold]Ready. Drop files into the watch folder. Press Ctrl+C to stop.[/bold]\n")

    def shutdown(sig, frame):
        console.print("\n[bold yellow]Shutting down...[/bold yellow]")
        observer.stop()
        observer.join()
        console.print("[bold green]Goodbye.[/bold green]")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
