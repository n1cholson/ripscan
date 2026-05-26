# ripscan

Scan ripped TV episode files on disk and append any missing rows to your movie/TV inventory spreadsheet, following rules in `MOVIE_AND_TV_SPREADSHEET_RULES.md`.

## Install

```bash
pip install -e ".[dev]"
```

## Rules file

Point `--rules` at your claw rules file (see `config/MOVIE_AND_TV_SPREADSHEET_RULES.example.md` for the expected keys). At minimum you need:

- `spreadsheet_path` — CSV or `.xlsx` inventory file
- Column names for show, season, episode, and optional title/file/status

## Hawaii Five-O (2010) — seasons 5–10

On your Windows machine (paths from your claw setup):

```powershell
ripscan --rules "C:\Users\kenni\claw\MOVIE_AND_TV_SPREADSHEET_RULES.md" add-tv `
  --show-dir "H:\TV Shows\Hawaii Five-O (2010)" `
  --seasons 5-10
```

Preview without writing the sheet:

```powershell
ripscan --rules "C:\Users\kenni\claw\MOVIE_AND_TV_SPREADSHEET_RULES.md" add-tv `
  --show-dir "H:\TV Shows\Hawaii Five-O (2010)" `
  --seasons 5-10 `
  --dry-run
```

If the show name in your spreadsheet differs from the folder name, pass `--show-name "Hawaii Five-0"`.

## Tests

```bash
pytest
```
