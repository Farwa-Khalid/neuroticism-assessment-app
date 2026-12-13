#!/bin/bash
# Nightly app update, run by cron (see "crontab -l").
#  1. Download the newest image from ghcr.io, if there is one.
#  2. "up -d" recreates the app ONLY if the image changed; otherwise nothing happens.
#  3. Delete old images that are no longer used, so the disk does not fill up.
# Output is appended to ~/chatbot/update.log.

cd "$HOME/chatbot" || exit 1

echo "=== $(date -u '+%Y-%m-%d %H:%M UTC') ==="
docker compose pull --quiet
docker compose up -d 2>&1 | grep -E "Recreate|Started|Error" || echo "No new version."
docker image prune -f | tail -1
