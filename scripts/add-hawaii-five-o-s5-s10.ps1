# Add Hawaii Five-O (2010) seasons 5-10 to the media inventory spreadsheet.
# Requires: pip install -e .  (from repo root)

$Rules = "C:\Users\kenni\claw\MOVIE_AND_TV_SPREADSHEET_RULES.md"
$ShowDir = "H:\TV Shows\Hawaii Five-O (2010)"

ripscan --rules $Rules add-tv --show-dir $ShowDir --seasons 5-10 @args
