"""Tests for ripscan."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from ripscan.rules import load_rules
from ripscan.scanner import scan_tv_show
from ripscan.spreadsheet import append_episodes, read_spreadsheet


@pytest.fixture
def rules_file(tmp_path: Path) -> Path:
    spreadsheet = tmp_path / "inventory.csv"
    spreadsheet.write_text("Show,Season,Episode,Episode Title,File,Status\n", encoding="utf-8")
    rules_path = tmp_path / "rules.md"
    rules_path.write_text(
        f"""# Rules
- **spreadsheet_path**: `{spreadsheet.as_posix()}`
- **show_column**: `Show`
- **season_column**: `Season`
- **episode_column**: `Episode`
- **title_column**: `Episode Title`
- **file_column**: `File`
- **status_column**: `Status`
- **default_status**: `Ripped`
""",
        encoding="utf-8",
    )
    return rules_path


def test_scan_and_append_episodes(tmp_path: Path, rules_file: Path) -> None:
    rules = load_rules(rules_file)
    show_dir = tmp_path / "Hawaii Five-O (2010)"
    season_dir = show_dir / "Season 05"
    season_dir.mkdir(parents=True)
    (season_dir / "Hawaii Five-O (2010) - S05E01 - Pilot.mkv").write_bytes(b"x")
    (season_dir / "Hawaii Five-O (2010) - S05E02 - Second.mkv").write_bytes(b"x")

    episodes = scan_tv_show(show_dir, season_range=(5, 5), rules=rules)
    assert len(episodes) == 2
    assert episodes[0].season == 5 and episodes[0].episode == 1

    added = append_episodes(rules, "Hawaii Five-O (2010)", episodes)
    assert len(added) == 2

    headers, rows = read_spreadsheet(rules.spreadsheet_path)
    assert len(rows) == 2
    assert rows[0]["Show"] == "Hawaii Five-O (2010)"
    assert rows[0]["Season"] == "5"
    assert rows[0]["Episode"] == "1"
    assert rows[0]["Status"] == "Ripped"

    added_again = append_episodes(rules, "Hawaii Five-O (2010)", episodes)
    assert len(added_again) == 0


def test_season_range_filter(tmp_path: Path, rules_file: Path) -> None:
    rules = load_rules(rules_file)
    show_dir = tmp_path / "Show"
    for season in (4, 5, 6):
        d = show_dir / f"Season {season:02d}"
        d.mkdir(parents=True)
        (d / f"Show - S{season:02d}E01.mkv").write_bytes(b"x")

    episodes = scan_tv_show(show_dir, season_range=(5, 5), rules=rules)
    assert [e.season for e in episodes] == [5]


def test_cli_dry_run(tmp_path: Path, rules_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from ripscan.cli import main

    rules = load_rules(rules_file)
    show_dir = tmp_path / "Hawaii Five-O (2010)" / "Season 10"
    show_dir.mkdir(parents=True)
    (show_dir / "Hawaii Five-O (2010) - S10E22 - Finale.mkv").write_bytes(b"x")

    rc = main(
        [
            "--rules",
            str(rules_file),
            "add-tv",
            "--show-dir",
            str(show_dir.parent),
            "--seasons",
            "10",
            "--dry-run",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "Would add 1" in out
    _, rows = read_spreadsheet(rules.spreadsheet_path)
    assert len(rows) == 0
