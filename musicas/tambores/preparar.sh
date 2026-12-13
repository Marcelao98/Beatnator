#!/usr/bin/env bash
# Drums of Liberation (One Piece, Gear 5; Kohei Tanaka) → dados/. Fica fora do git.
# Baixa do YouTube (nhr0igKYIMQ, "Luffy - Gear 5 - Drums of Liberation", 156 s), separa com demucs (4 stems),
# estica 1,2× sem mudar a altura (115,65 → 138,78 bpm; rubberband do ffmpeg) e recorta a batida do coração (24,35 s).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)/dados"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"
"$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$D/gravacao.%(ext)s" "https://www.youtube.com/watch?v=nhr0igKYIMQ"
"$VENV/demucs" -n htdemucs -o "$TMP/sep" "$D/gravacao.wav"
for s in vocals bass drums other; do cp "$TMP/sep/htdemucs/gravacao/$s.wav" "$D/$s.wav"; done
for f in gravacao:grav-138 drums:drums-138; do
  ffmpeg -nostdin -v error -y -i "$D/${f%%:*}.wav" -af "rubberband=tempo=1.2:transients=crisp:pitchq=quality" -ar 44100 "$D/${f##*:}.wav"; done
ffmpeg -nostdin -v error -y -ss 24.35 -t 1.9 -i "$D/gravacao.wav" -ar 44100 "$D/coracao.wav"
rm -rf "$TMP"; ls -la "$D"
# v4: a gravação em cada andamento dos drops, e os CANHÕES da Abertura 1812 de Tchaikovsky
# (youtube LGPqtXv72Wg, Cincinnati Symphony sincronizada com canhões de 105 mm): 8 tiros de 1,7 s.
D="$(cd "$(dirname "$0")" && pwd)/dados"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"
for b in 144 154 166; do f=$(python3 -c "print(round($b/115.65,5))")
  ffmpeg -nostdin -v error -y -i "$D/gravacao.wav" -af "rubberband=tempo=$f:transients=crisp:pitchq=quality" -ar 44100 "$D/grav-$b.wav"; done
"$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/1812.%(ext)s" "https://www.youtube.com/watch?v=LGPqtXv72Wg"
i=1; for t in 44.29 46.77 48.01 49.69 171.29 174.07 180.97 190.51; do
  ffmpeg -nostdin -v error -y -ss $t -t 1.7 -i "$TMP/1812.wav" -ar 44100 "$D/canhao-$i.wav"; i=$((i+1)); done
rm -rf "$TMP"
