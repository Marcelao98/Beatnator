#!/usr/bin/env bash
# A voz do Flávio Venturini (Clube da Esquina nº 2, com a letra do Márcio Borges; canal oficial dele) → dados/{vocals,bass,drums,other}.wav. Fica fora do git.
# Baixa do YouTube (RteUq24s1gA, 269 s) e separa com demucs (htdemucs, 4 stems).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"
"$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/orig.%(ext)s" "https://www.youtube.com/watch?v=RteUq24s1gA"
cp "$TMP/orig.wav" "$D/dados/gravacao.wav"
"$VENV/demucs" -n htdemucs -o "$TMP/sep" "$TMP/orig.wav"
for s in vocals bass drums other; do cp "$TMP/sep/htdemucs/orig/$s.wav" "$D/dados/$s.wav"; done
rm -rf "$TMP"; ls -la "$D/dados"
