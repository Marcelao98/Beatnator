#!/usr/bin/env bash
# A voz da gravação original (OST de Three Houses) → dados/voz-original.wav + dados/voz-8vb.wav (uma 8ª abaixo).
# Baixa do YouTube, separa com demucs (htdemucs, 2 stems) e abaixa a 8ª com rubberband (ffmpeg). Fica fora do git.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"
"$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/orig.%(ext)s" "https://www.youtube.com/watch?v=xsy6l1Dhh2M"
"$VENV/demucs" -n htdemucs --two-stems vocals -o "$TMP/sep" "$TMP/orig.wav"
cp "$TMP/sep/htdemucs/orig/vocals.wav" "$D/dados/voz-original.wav"
ffmpeg -nostdin -v error -y -i "$D/dados/voz-original.wav" -af "rubberband=pitch=0.5:formant=preserved:transients=smooth" "$D/dados/voz-8vb.wav"
rm -rf "$TMP"; echo "$D/dados/voz-original.wav  $D/dados/voz-8vb.wav"
