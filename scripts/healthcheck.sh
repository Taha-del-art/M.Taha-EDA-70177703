#!/bin/bash
# healthcheck.sh - checks HTTP status of /health.txt and logs the result.
# Exit codes: 0 = healthy (HTTP 200), 1 = unhealthy, 2 = curl missing.

URL="${1:-http://localhost/health.txt}"
LOG="$HOME/logs/healthcheck.log"
mkdir -p "$HOME/logs"

if ! command -v curl >/dev/null 2>&1; then
    echo "Error: curl is not installed" >&2
    exit 2
fi

CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "$URL")
NOW=$(date '+%Y-%m-%d %H:%M:%S')

if [ "$CODE" = "200" ]; then
    echo "$NOW OK (HTTP $CODE)" >> "$LOG"
    echo "Healthy: HTTP $CODE"
    exit 0
else
    echo "$NOW FAIL (HTTP $CODE)" >> "$LOG"
    echo "Error: site unhealthy, got HTTP $CODE from $URL" >&2
    exit 1
fi
