"""Scan TV show directories for episode video files."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .rules import Rules


@dataclass(frozen=True)
class EpisodeFile:
    season: int
    episode: int
    path: Path
    episode_title: str | None = None


def _season_from_folder(folder_name: str, rules: Rules) -> int | None:
    for pattern in rules.season_folder_patterns:
        match = re.match(pattern, folder_name)
        if match:
            return int(match.group("season"))
    return None


def _episode_from_filename(name: str, rules: Rules) -> tuple[int, int] | None:
    for pattern in rules.episode_patterns:
        match = re.search(pattern, name)
        if match:
            return int(match.group("season")), int(match.group("episode"))
    return None


def _episode_title_from_filename(stem: str, season: int, episode: int) -> str | None:
    """Extract trailing episode title after SxxExx when present."""
    match = re.search(
        rf"(?i)S0*{season}E0*{episode}\s*[-–—]\s*(.+)$",
        stem,
    )
    if match:
        return match.group(1).strip()
    return None


def scan_tv_show(
    show_dir: Path,
    *,
    show_name: str | None = None,
    season_range: tuple[int, int] | None = None,
    rules: Rules,
) -> list[EpisodeFile]:
    """Find episode files under a TV show folder, optionally filtered by season range."""
    if not show_dir.is_dir():
        raise FileNotFoundError(f"TV show directory not found: {show_dir}")

    display_name = show_name or show_dir.name
    min_season = season_range[0] if season_range else None
    max_season = season_range[1] if season_range else None

    found: dict[tuple[int, int], EpisodeFile] = {}

    for path in show_dir.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in rules.video_extensions:
            continue

        season: int | None = None
        episode: int | None = None

        parent_season = _season_from_folder(path.parent.name, rules)
        parsed = _episode_from_filename(path.stem, rules)
        if parsed:
            season, episode = parsed
        elif parent_season is not None:
            ep_match = re.search(r"(?i)(?:E|Episode[\s._-]*)0*(\d+)", path.stem)
            if ep_match:
                season, episode = parent_season, int(ep_match.group(1))

        if season is None or episode is None:
            continue
        if min_season is not None and season < min_season:
            continue
        if max_season is not None and season > max_season:
            continue

        title = _episode_title_from_filename(path.stem, season, episode)
        key = (season, episode)
        existing = found.get(key)
        if existing is None or len(path.name) > len(existing.path.name):
            found[key] = EpisodeFile(
                season=season,
                episode=episode,
                path=path,
                episode_title=title,
            )

    return sorted(found.values(), key=lambda e: (e.season, e.episode))
