#!/bin/bash
# backup.sh - creates a timestamped tar.gz backup of the site folder in ~/backups
# and keeps only the last 3 backups.
# Exit codes: 0 = ok, 1 = source folder missing, 2 = cannot create backup dir, 3 = tar failed.

SRC="${1:-$HOME/project/site}"
DEST="$HOME/backups"

if [ ! -d "$SRC" ]; then
    echo "Error: source folder $SRC not found" >&2
    exit 1
fi
mkdir -p "$DEST" || { echo "Error: cannot create $DEST" >&2; exit 2; }

FILE="$DEST/site-backup-$(date +%Y%m%d-%H%M%S).tar.gz"
tar -czf "$FILE" -C "$(dirname "$SRC")" "$(basename "$SRC")" \
    || { echo "Error: backup failed" >&2; exit 3; }

# keep only the newest 3 backups
ls -1t "$DEST"/site-backup-*.tar.gz | tail -n +4 | xargs -r rm --

echo "Backup created: $FILE"
exit 0
