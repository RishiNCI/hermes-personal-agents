#!/bin/bash
# Nightly backup of all agent config, memory, secrets and data. Root-only, 14 days kept.
set -euo pipefail
d=/root/backups; ts=$(date +%F); f="$d/hermes-$ts.tar.gz"
cd /root
tar czf "$f.tmp" --exclude="*/cache/*" --exclude="*/image_cache/*" --exclude="*/audio_cache/*" --exclude="*/node_modules/*" \
  --exclude="*/logs/*" --exclude="*/installs/*" \
  .hermes/config.yaml .hermes/.env .hermes/memories .hermes/cron .hermes/state.db .hermes/SOUL.md .hermes/plugins \
  .hermes/profiles nutri opsmentor mailpilot job-agent .config/himalaya 2>/dev/null || [ $? -eq 1 ]
mv "$f.tmp" "$f"; chmod 600 "$f"
find "$d" -name "hermes-*.tar.gz" -mtime +14 -delete
echo "backup ok: $f ($(du -h "$f" | cut -f1))"
