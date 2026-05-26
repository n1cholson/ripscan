# Movie and TV Spreadsheet Rules (example)

Copy this file to your claw folder as `MOVIE_AND_TV_SPREADSHEET_RULES.md` and adjust paths/columns to match your inventory sheet.

## Configuration

- **spreadsheet_path**: `C:/Users/kenni/claw/media-inventory.xlsx`
- **tv_tab**: `TV Shows`
- **show_column**: `Show`
- **season_column**: `Season`
- **episode_column**: `Episode`
- **title_column**: `Episode Title`
- **file_column**: `File`
- **status_column**: `Status`
- **default_status**: `Ripped`

## Filename patterns

- **episode_patterns**: `(?i)S(?P<season>\d{1,2})E(?P<episode>\d{1,3})`
- **episode_patterns**: `(?i)(?P<season>\d{1,2})x(?P<episode>\d{1,3})`

## Season folders

- **season_folder_patterns**: `(?i)^Season[\s._-]*0*(?P<season>\d+)$`
- **season_folder_patterns**: `(?i)^S[\s._-]*0*(?P<season>\d+)$`

## Video extensions

- **video_extensions**: `.mkv`
- **video_extensions**: `.mp4`
- **video_extensions**: `.m4v`

## Behavior

- Only rows with matching **Show**, **Season**, and **Episode** are treated as duplicates.
- New rows copy your spreadsheet header; **Status** is set to **default_status** for new rips.
