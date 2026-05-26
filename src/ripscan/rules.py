"""Parse MOVIE_AND_TV_SPREADSHEET_RULES.md into structured configuration."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Rules:
    spreadsheet_path: Path
    tv_tab: str | None = None
    show_column: str = "Show"
    season_column: str = "Season"
    episode_column: str = "Episode"
    title_column: str = "Episode Title"
    file_column: str = "File"
    status_column: str = "Status"
    default_status: str = "Ripped"
    episode_patterns: list[str] = field(
        default_factory=lambda: [
            r"(?i)S(?P<season>\d{1,2})E(?P<episode>\d{1,3})",
            r"(?i)(?P<season>\d{1,2})x(?P<episode>\d{1,3})",
        ]
    )
    video_extensions: tuple[str, ...] = (".mkv", ".mp4", ".m4v", ".avi", ".ts")
    season_folder_patterns: list[str] = field(
        default_factory=lambda: [
            r"(?i)^Season[\s._-]*0*(?P<season>\d+)$",
            r"(?i)^S[\s._-]*0*(?P<season>\d+)$",
            r"(?i)^Season[\s._-]*(?P<season>\d+)$",
        ]
    )


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    if value.startswith("`") and value.endswith("`"):
        return value[1:-1]
    return value


def _parse_key_value_line(line: str) -> tuple[str, str] | None:
    line = line.strip()
    if not line or line.startswith("#"):
        return None

    match = re.match(
        r"^[-*]?\s*(?:\*\*)?(?P<key>[A-Za-z][A-Za-z0-9 _-]+)(?:\*\*)?\s*[:=]\s*(?P<value>.+?)\s*$",
        line,
    )
    if match:
        return match.group("key").strip().lower().replace(" ", "_"), _strip_quotes(
            match.group("value")
        )

    match = re.match(r"^`(?P<key>[^`]+)`\s*:\s*(?P<value>.+?)\s*$", line)
    if match:
        return match.group("key").strip().lower().replace(" ", "_"), _strip_quotes(
            match.group("value")
        )
    return None


def load_rules(path: Path) -> Rules:
    """Load rules from a markdown file with key/value configuration lines."""
    text = path.read_text(encoding="utf-8")
    values: dict[str, str] = {}
    list_values: dict[str, list[str]] = {}

    for raw_line in text.splitlines():
        parsed = _parse_key_value_line(raw_line)
        if not parsed:
            continue
        key, value = parsed
        if key.endswith("_patterns") or key.endswith("_extensions"):
            list_values.setdefault(key, []).append(value)
        else:
            values[key] = value

    spreadsheet = values.get("spreadsheet_path") or values.get("spreadsheet")
    if not spreadsheet:
        raise ValueError(
            f"{path}: missing spreadsheet_path (or spreadsheet) in rules file"
        )

    rules = Rules(spreadsheet_path=Path(spreadsheet).expanduser())

    column_map = {
        "show_column": "show_column",
        "season_column": "season_column",
        "episode_column": "episode_column",
        "title_column": "title_column",
        "episode_title_column": "title_column",
        "file_column": "file_column",
        "status_column": "status_column",
        "tv_tab": "tv_tab",
        "default_status": "default_status",
    }
    for rules_key, file_key in column_map.items():
        if file_key in values:
            setattr(rules, rules_key, values[file_key])

    if "episode_patterns" in list_values:
        rules.episode_patterns = list_values["episode_patterns"]
    if "video_extensions" in list_values:
        rules.video_extensions = tuple(
            ext if ext.startswith(".") else f".{ext}"
            for ext in list_values["video_extensions"]
        )
    if "season_folder_patterns" in list_values:
        rules.season_folder_patterns = list_values["season_folder_patterns"]

    return rules
