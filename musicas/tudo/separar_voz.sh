#!/usr/bin/env bash
# A voz do Milton (gravação original, Clube da Esquina 1972) → dados/{vocals,bass,drums,other}.wav. Fica fora do git.
# Baixa do YouTube (v43du81eZHw, mesma master do MP3 do álbum, 176 s) e separa com demucs (htdemucs, 4 stems).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"
"$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/orig.%(ext)s" "https://www.youtube.com/watch?v=v43du81eZHw"
cp "$TMP/orig.wav" "$D/dados/gravacao.wav"
"$VENV/demucs" -n htdemucs -o "$TMP/sep" "$TMP/orig.wav"
for s in vocals bass drums other; do cp "$TMP/sep/htdemucs/orig/$s.wav" "$D/dados/$s.wav"; done
rm -rf "$TMP"; ls -la "$D/dados"
