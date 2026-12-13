#!/usr/bin/env bash
# Os dois Dies irae: a gravação do Verdi (youtube X6cogix3cwQ) → dados/verdi.wav, coro separado com demucs →
# dados/verdi-coro.wav e dados/verdi-orquestra.wav (44,1 kHz). O Mozart vem de ../dies-irae-mozart/dados (preparar.sh de lá).
# Ficam fora do git.  Uso: bash preparar.sh
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"; mkdir -p "$D/dados"
[ -f "$D/dados/verdi.wav" ] || { "$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/verdi.%(ext)s" "https://www.youtube.com/watch?v=X6cogix3cwQ"; cp "$TMP/verdi.wav" "$D/dados/verdi.wav"; }
[ -f "$D/dados/verdi-coro.wav" ] || { "$VENV/demucs" -n htdemucs --two-stems vocals -o "$TMP/sep" "$D/dados/verdi.wav" >/dev/null 2>&1
  cp "$TMP/sep/htdemucs/verdi/vocals.wav" "$D/dados/verdi-coro.wav"; cp "$TMP/sep/htdemucs/verdi/no_vocals.wav" "$D/dados/verdi-orquestra.wav"; }
rm -rf "$TMP"; ls -la "$D/dados"
