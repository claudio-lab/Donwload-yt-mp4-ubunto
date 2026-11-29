#!/usr/bin/env bash
# Atualiza o yt-dlp (o YouTube muda com frequência; atualize se os downloads começarem a falhar)
set -e
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
"$APP_DIR/.venv/bin/pip" install --upgrade yt-dlp
echo "✔ yt-dlp atualizado."
