#!/usr/bin/env bash
# Hope × Dies irae (a batalha): arranjo.py -> WAV -> mp3 a −14 LUFS (pico −1 dB).  Uso: bash fazer.sh [versao]
# Antes, uma vez: bash ../dies-irae-mozart/preparar.sh (a gravação do Abbado e o coro separado, fora do git).
# As partituras vêm de ../hope/dados/notas.json e ../dies-irae-mozart/dados/{notas,batidas}.json.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; PY="${RETRONATOR_PY:-$HOME/.local/share/clube-mega/venv/bin/python}"
V="${1:-v1}"; W="$RAIZ/saida/hope-irae-$V.wav"
"$PY" -I "$D/${ARRANJO:-arranjo.py}" "$W"
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(min(-14-float(j["input_i"]), -1-float(j["input_tp"])), 2))')
ffmpeg -nostdin -v error -y -i "$W" -af "volume=${ganho}dB" -b:a 256k -metadata title="Hope × Dies Irae" \
  -metadata artist="A Beat of Hope" -metadata composer="dai (Hope, Umineko) × W. A. Mozart (Dies irae; coro: Swedish Radio Choir, Berliner Philharmoniker, Claudio Abbado)" "$RAIZ/saida/hope-irae-$V.mp3"
echo "ganho ${ganho} dB -> $RAIZ/saida/hope-irae-$V.mp3"
