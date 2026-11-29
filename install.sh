#!/usr/bin/env bash
# Instala o YT MP4 Downloader no Ubuntu
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$APP_DIR/.venv"

echo "==> A instalar dependências do sistema (pede a senha sudo)…"
sudo apt update
sudo apt install -y python3 python3-venv python3-tk ffmpeg

echo "==> A criar ambiente virtual e instalar yt-dlp…"
python3 -m venv "$VENV"
"$VENV/bin/pip" install --upgrade pip
"$VENV/bin/pip" install --upgrade yt-dlp

echo "==> A criar atalho no menu de aplicações…"
mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/yt-mp4.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=YT MP4 Downloader
Comment=Baixar vídeos do YouTube em MP4
Exec=$VENV/bin/python $APP_DIR/yt_mp4.py
Icon=video-x-generic
Terminal=false
Categories=AudioVideo;Network;
EOF
chmod +x "$HOME/.local/share/applications/yt-mp4.desktop"

cat > "$APP_DIR/run.sh" <<EOF
#!/usr/bin/env bash
exec "$VENV/bin/python" "$APP_DIR/yt_mp4.py"
EOF
chmod +x "$APP_DIR/run.sh"

echo ""
echo "✔ Instalado! Procure 'YT MP4 Downloader' no menu, ou corra: $APP_DIR/run.sh"
