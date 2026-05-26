# AGENTS.md

## Cursor Cloud specific instructions

### Development

```bash
pip install -e ".[dev]"
pytest
```

### Local-only data

This tool reads `MOVIE_AND_TV_SPREADSHEET_RULES.md` and TV folders from the user's machine (e.g. `C:\Users\kenni\claw\` and `H:\TV Shows\`). Cloud agents cannot access those paths; implement and test with fixtures under `tests/`, then document the exact `ripscan add-tv` command for the user to run locally.

### Hawaii Five-O task

```text
ripscan --rules "<rules.md>" add-tv --show-dir "<Hawaii Five-O (2010) folder>" --seasons 5-10
```

Use `--dry-run` first when validating against a live spreadsheet.
