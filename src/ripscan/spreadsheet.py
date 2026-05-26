"""Read and update movie/TV inventory spreadsheets (CSV or Excel)."""

from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook, load_workbook

from .rules import Rules
from .scanner import EpisodeFile


def _normalize_header(name: str) -> str:
    return name.strip().lower()


def _read_csv(path: Path, tab: str | None) -> tuple[list[str], list[dict[str, str]]]:
    del tab  # CSV has no tabs
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"No header row in {path}")
        headers = list(reader.fieldnames)
        rows = [{h: (row.get(h) or "").strip() for h in headers} for row in reader]
    return headers, rows


def _write_csv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({h: row.get(h, "") for h in headers})


def _read_xlsx(path: Path, tab: str | None) -> tuple[list[str], list[dict[str, str]]]:
    workbook = load_workbook(path)
    sheet_name = tab or workbook.sheetnames[0]
    if sheet_name not in workbook.sheetnames:
        raise ValueError(f"Worksheet {sheet_name!r} not found in {path}")
    sheet = workbook[sheet_name]
    rows_iter = sheet.iter_rows(values_only=True)
    try:
        header_row = next(rows_iter)
    except StopIteration:
        raise ValueError(f"Empty worksheet {sheet_name!r} in {path}") from None
    headers = [str(cell).strip() if cell is not None else "" for cell in header_row]
    rows: list[dict[str, str]] = []
    for values in rows_iter:
        if values is None or all(v is None or str(v).strip() == "" for v in values):
            continue
        row = {}
        for idx, header in enumerate(headers):
            if not header:
                continue
            value = values[idx] if idx < len(values) else ""
            row[header] = "" if value is None else str(value).strip()
        rows.append(row)
    return headers, rows


def _write_xlsx(
    path: Path, tab: str | None, headers: list[str], rows: list[dict[str, str]]
) -> None:
    if path.exists():
        workbook = load_workbook(path)
        sheet_name = tab or workbook.sheetnames[0]
        if sheet_name in workbook.sheetnames:
            del workbook[sheet_name]
        sheet = workbook.create_sheet(sheet_name, 0)
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = tab or "TV Shows"

    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(h, "") for h in headers])
    workbook.save(path)


def read_spreadsheet(path: Path, tab: str | None = None) -> tuple[list[str], list[dict[str, str]]]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _read_csv(path, tab)
    if suffix in {".xlsx", ".xlsm"}:
        return _read_xlsx(path, tab)
    raise ValueError(f"Unsupported spreadsheet format: {path}")


def write_spreadsheet(
    path: Path,
    headers: list[str],
    rows: list[dict[str, str]],
    tab: str | None = None,
) -> None:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        _write_csv(path, headers, rows)
        return
    if suffix in {".xlsx", ".xlsm"}:
        _write_xlsx(path, tab, headers, rows)
        return
    raise ValueError(f"Unsupported spreadsheet format: {path}")


def _row_key(
    row: dict[str, str],
    rules: Rules,
    show_name: str,
) -> tuple[str, int, int] | None:
    show = row.get(rules.show_column, "").strip()
    if show and show.lower() != show_name.lower():
        return None
    try:
        season = int(row.get(rules.season_column, "").strip())
        episode = int(row.get(rules.episode_column, "").strip())
    except ValueError:
        return None
    return (show_name.lower(), season, episode)


def existing_episode_keys(
    rows: list[dict[str, str]], rules: Rules, show_name: str
) -> set[tuple[str, int, int]]:
    keys: set[tuple[str, int, int]] = set()
    for row in rows:
        key = _row_key(row, rules, show_name)
        if key:
            keys.add(key)
    return keys


def append_episodes(
    rules: Rules,
    show_name: str,
    episodes: list[EpisodeFile],
    *,
    dry_run: bool = False,
) -> list[EpisodeFile]:
    """Add rows for episodes not already listed in the spreadsheet."""
    path = rules.spreadsheet_path
    headers, rows = read_spreadsheet(path, rules.tv_tab)
    existing = existing_episode_keys(rows, rules, show_name)

    added: list[EpisodeFile] = []
    for ep in episodes:
        key = (show_name.lower(), ep.season, ep.episode)
        if key in existing:
            continue
        new_row = {h: "" for h in headers}
        new_row[rules.show_column] = show_name
        new_row[rules.season_column] = str(ep.season)
        new_row[rules.episode_column] = str(ep.episode)
        if ep.episode_title and rules.title_column in headers:
            new_row[rules.title_column] = ep.episode_title
        if rules.file_column in headers:
            new_row[rules.file_column] = str(ep.path)
        if rules.status_column in headers:
            new_row[rules.status_column] = rules.default_status
        rows.append(new_row)
        existing.add(key)
        added.append(ep)

    if added and not dry_run:
        write_spreadsheet(path, headers, rows, rules.tv_tab)
    return added
