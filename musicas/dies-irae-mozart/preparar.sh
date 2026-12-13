#!/usr/bin/env bash
# Dies irae (Mozart, Requiem K. 626): a gravação do Abbado (Berliner Philharmoniker + Coro da Rádio Sueca, Catedral de
# Salzburgo, 1999; youtube 0T7eMctuJLQ, medici.tv, 120 s) → dados/gravacao.wav, e o coro separado com demucs →
# dados/vocals.wav (coro) e dados/orquestra.wav (o resto). Ficam fora do git.  Uso: bash preparar.sh
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"; mkdir -p "$D/dados"
[ -f "$D/dados/gravacao.wav" ] || { "$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/orig.%(ext)s" "https://www.youtube.com/watch?v=0T7eMctuJLQ"; cp "$TMP/orig.wav" "$D/dados/gravacao.wav"; }
[ -f "$D/dados/vocals.wav" ] || { "$VENV/demucs" -n htdemucs --two-stems vocals -o "$TMP/sep" "$D/dados/gravacao.wav"
  cp "$TMP/sep/htdemucs/gravacao/vocals.wav" "$D/dados/vocals.wav"; cp "$TMP/sep/htdemucs/gravacao/no_vocals.wav" "$D/dados/orquestra.wav"; }
rm -rf "$TMP"; ls -la "$D/dados"
