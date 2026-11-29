#!/usr/bin/env python3
"""search.py — a simple DuckDuckGo command-line search tool powered by ddgs.

Usage:
    python search.py "query" [-n 5] [--news] [--region fr-fr]
    python search.py "query" --save results.json
    python search.py --history
    python search.py            # interactive mode
"""

import argparse
import json
import shutil
import sys
import textwrap
from datetime import datetime
from pathlib import Path

from ddgs import DDGS

# ---------------------------------------------------------------------------
# Colors (auto-disabled when output is not a terminal)
# ---------------------------------------------------------------------------

_USE_COLOR = sys.stdout.isatty()


def _ansi(code: str) -> str:
    return code if _USE_COLOR else ""


class C:
    CYAN = _ansi("\033[36m")
    GRAY = _ansi("\033[90m")
    DIM = _ansi("\033[2m")
    YELLOW = _ansi("\033[33m")
    RED = _ansi("\033[31m")
    GREEN = _ansi("\033[32m")
    RESET = _ansi("\033[0m")
    BOLD = _ansi("\033[1m")

HISTORY_FILE = Path("history.log")
SEPARATOR = _ansi("\033[90m") + "─" * 60 + C.RESET


def log_history(query: str) -> None:
    """Append a timestamped query to history.log."""
    timestamp = datetime.now().isoformat(timespec="seconds")
    with HISTORY_FILE.open("a", encoding="utf-8") as fh:
        fh.write(f"{timestamp}\t{query}\n")


def show_history() -> None:
    """Print previously logged searches."""
    if not HISTORY_FILE.exists() or HISTORY_FILE.stat().st_size == 0:
        print(f"{C.YELLOW}No search history yet.{C.RESET}")
        return

    print(f"{C.BOLD}Search history{C.RESET}\n")
    with HISTORY_FILE.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            timestamp, _, query = line.partition("\t")
            print(f"  {C.DIM}{timestamp}{C.RESET}  {query}")


# ---------------------------------------------------------------------------
# Searching
# ---------------------------------------------------------------------------

def run_search(query: str, nombre: int, news: bool, region: str):
    """Query DuckDuckGo via ddgs and return a list of result dicts."""
    try:
        with DDGS() as ddgs:
            if news:
                results = list(ddgs.news(query, region=region, max_results=nombre))
            else:
                results = list(
                    ddgs.text(query, region=region, max_results=nombre)
                )
    except Exception as exc:  # network errors, rate limits, parse failures, ...
        print(f"{C.RED}Search failed: {exc}{C.RESET}", file=sys.stderr)
        return []

    return results


def print_results(results, news: bool) -> None:
    """Pretty-print results with ANSI colors and wrapped snippets."""
    if not results:
        print(f"{C.YELLOW}No results found.{C.RESET}")
        return

    width = max(40, (shutil.get_terminal_size((100, 24)).columns or 100) - 4)
    url_width = width - 2

    for res in results:
        title = res.get("title") or "(no title)"
        url = res.get("href") or res.get("url", "")
        body = res.get("body") or res.get("description", "")

        # Title, wrapped so long titles don't break the layout
        for j, line in enumerate(textwrap.wrap(title, width=width)):
            prefix = f"{C.BOLD}{C.CYAN}▸{C.RESET} " if j == 0 else "  "
            print(f"{prefix}{C.BOLD}{line}{C.RESET}")

        # News metadata: source and date on one dim line
        if news:
            source = res.get("source", "unknown")
            date = res.get("date", "")
            if date:
                date = date[:10]  # keep just the date part
            meta = " · ".join(p for p in (source, date) if p)
            print(f"  {C.DIM}{meta}{C.RESET}")

        # URL, truncated to one line
        if url:
            print(f"  {C.GRAY}{textwrap.shorten(url, width=url_width, placeholder='…')}{C.RESET}")

        # Snippet
        if body:
            snippet = textwrap.shorten(body, width=width, placeholder="…")
            for line in textwrap.wrap(snippet, width=width):
                print(f"  {line}")

        print(SEPARATOR)
        print()


def save_results(results, filename: str) -> None:
    """Export results to a JSON file."""
    try:
        with open(filename, "w", encoding="utf-8") as fh:
            json.dump(results, fh, ensure_ascii=False, indent=2)
        print(f"{C.GREEN}Saved {len(results)} result(s) to {filename}{C.RESET}")
    except OSError as exc:
        print(f"{C.RED}Could not save results: {exc}{C.RESET}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def interactive_loop(args) -> None:
    """Prompt for searches until the user types exit/quit."""
    print(f"{C.BOLD}Interactive mode — type 'exit' or 'quit' to stop.{C.RESET}\n")
    while True:
        try:
            query = input(f"{C.CYAN}❯{C.RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not query:
            continue
        if query.lower() in ("exit", "quit"):
            break

        log_history(query)
        results = run_search(query, args.nombre, args.news, args.region)
        print_results(results, args.news)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="search.py",
        description="Search the web with DuckDuckGo (via ddgs, no API key).",
    )
    parser.add_argument("query", nargs="?", help="search query (omit for interactive mode)")
    parser.add_argument(
        "-n", "--nombre", type=int, default=5,
        help="number of results to return (default: 5)",
    )
    parser.add_argument(
        "--news", action="store_true",
        help="search news instead of general web results",
    )
    parser.add_argument(
        "--region", default="fr-fr",
        help="region/locale for results, e.g. fr-fr, us-en (default: fr-fr)",
    )
    parser.add_argument(
        "--save", metavar="FILE", default=None,
        help="export the results of the current search to a JSON file",
    )
    parser.add_argument(
        "--history", action="store_true",
        help="show past searches and exit",
    )
    args = parser.parse_args()

    if args.nombre < 1:
        parser.error("-n/--nombre must be at least 1")

    if args.history:
        show_history()
        return

    if not args.query:
        interactive_loop(args)
        return

    log_history(args.query)
    results = run_search(args.query, args.nombre, args.news, args.region)
    print_results(results, args.news)

    if args.save:
        save_results(results, args.save)


if __name__ == "__main__":
    main()
