"""Command-line interface for ripscan."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .rules import load_rules
from .scanner import scan_tv_show
from .spreadsheet import append_episodes


def _parse_season_range(value: str) -> tuple[int, int]:
    if "-" in value:
        start, end = value.split("-", 1)
        return int(start.strip()), int(end.strip())
    season = int(value.strip())
    return season, season


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ripscan",
        description="Scan ripped TV folders and add new episodes to your inventory spreadsheet.",
    )
    parser.add_argument(
        "--rules",
        type=Path,
        required=True,
        help="Path to MOVIE_AND_TV_SPREADSHEET_RULES.md",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add_tv = sub.add_parser(
        "add-tv",
        help="Scan a TV show folder and append missing episodes to the spreadsheet",
    )
    add_tv.add_argument(
        "--show-dir",
        type=Path,
        required=True,
        help="Root folder for the TV series (e.g. H:/TV Shows/Hawaii Five-O (2010))",
    )
    add_tv.add_argument(
        "--show-name",
        help="Show name as it appears in the spreadsheet (default: folder name)",
    )
    add_tv.add_argument(
        "--seasons",
        type=_parse_season_range,
        help="Season range to include, e.g. 5-10 or 5",
    )
    add_tv.add_argument(
        "--dry-run",
        action="store_true",
        help="List episodes that would be added without writing the spreadsheet",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    rules = load_rules(args.rules)

    if args.command == "add-tv":
        show_name = args.show_name or args.show_dir.name
        episodes = scan_tv_show(
            args.show_dir,
            show_name=show_name,
            season_range=args.seasons,
            rules=rules,
        )
        added = append_episodes(
            rules,
            show_name,
            episodes,
            dry_run=args.dry_run,
        )
        if args.dry_run:
            print(f"Would add {len(added)} episode(s) to {rules.spreadsheet_path}")
        else:
            print(f"Added {len(added)} episode(s) to {rules.spreadsheet_path}")
        for ep in added:
            title = f" - {ep.episode_title}" if ep.episode_title else ""
            print(f"  S{ep.season:02d}E{ep.episode:02d}{title}: {ep.path}")
        print(f"Scanned {len(episodes)} file(s) in range; {len(episodes) - len(added)} already listed.")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
