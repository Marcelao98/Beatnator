#!/usr/bin/env bash
# Aqualung (Jethro Tull, 1971; canal oficial da banda, youtube N4zPu3ISCGs) → dados/{gravacao,vocals,bass,drums,other}.wav.
# Fica fora do git. O temporário fica no disco (não em /tmp, que é memória): a máquina tem 7 GB.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; mkdir -p "$D/dados"
TMP="$(mktemp -d "$D/dados/tmp.XXXX")"; trap 'rm -rf "$TMP"' EXIT
if [ ! -f "$D/dados/gravacao.wav" ]; then
  "$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/orig.%(ext)s" "https://www.youtube.com/watch?v=N4zPu3ISCGs"
  ffmpeg -nostdin -v error -y -i "$TMP/orig.wav" -ar 44100 -ac 2 "$D/dados/gravacao.wav"
fi
[ "${1:-}" = so-baixar ] && { ffprobe -v error -show_entries format=duration -of csv=p=0 "$D/dados/gravacao.wav"; exit; }
nice -n 10 "$VENV/demucs" -n htdemucs -o "$TMP/sep" "$D/dados/gravacao.wav"
for s in vocals bass drums other; do mv "$TMP/sep/htdemucs/gravacao/$s.wav" "$D/dados/$s.wav"; done
ls -la "$D/dados"
