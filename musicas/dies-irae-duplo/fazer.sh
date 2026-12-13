#!/usr/bin/env bash
# Os dois Dies irae (Mozart × Verdi) em trance, com os dois coros de verdade: arranjo.py -> WAV -> mp3 a −14 LUFS (pico −1 dB).  Uso: bash fazer.sh [versao]
# Antes, uma vez: bash ../dies-irae-mozart/preparar.sh e bash preparar.sh (gravações + coros separados, fora do git); as grades de batidas vêm no git.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; PY="${RETRONATOR_PY:-$HOME/.local/share/clube-mega/venv/bin/python}"
V="${1:-v1}"; W="$RAIZ/saida/dies-irae-duplo-$V.wav"
"$PY" -I "$D/${ARRANJO:-arranjo.py}" "$W"
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(min(-14-float(j["input_i"]), -1-float(j["input_tp"])), 2))')
ffmpeg -nostdin -v error -y -i "$W" -af "volume=${ganho}dB" -b:a 256k -metadata title="IraeEternum" \
  -metadata artist="A Beat of Hope" -metadata composer="Wolfgang Amadeus Mozart / Giuseppe Verdi" "$RAIZ/saida/dies-irae-duplo-$V.mp3"
echo "ganho ${ganho} dB -> $RAIZ/saida/dies-irae-duplo-$V.mp3"
