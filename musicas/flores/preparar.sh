#!/usr/bin/env bash
# Pra Não Dizer Que Não Falei das Flores (Geraldo Vandré, 1968): baixa a gravação (youtube KdvsXn8oVPY, canal
# "Geraldo Vandré - Topic", 361 s; link dele) → dados/gravacao.wav, e separa com demucs (htdemucs, 4 stems) →
# dados/{vocals,bass,drums,other}.wav. Ficam fora do git.  Uso: bash preparar.sh
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"; mkdir -p "$D/dados"
[ -f "$D/dados/gravacao.wav" ] || { "$VENV/yt-dlp" -q --no-warnings --no-playlist -x --audio-format wav -o "$TMP/orig.%(ext)s" "https://www.youtube.com/watch?v=KdvsXn8oVPY"
  ffmpeg -nostdin -v error -y -i "$TMP/orig.wav" -ar 44100 -ac 2 "$D/dados/gravacao.wav"; }
[ -f "$D/dados/vocals.wav" ] || { "$VENV/demucs" -n htdemucs -o "$TMP/sep" "$D/dados/gravacao.wav"
  for s in vocals bass drums other; do cp "$TMP/sep/htdemucs/gravacao/$s.wav" "$D/dados/$s.wav"; done; }
rm -rf "$TMP"; ls -la "$D/dados"
