#!/usr/bin/env bash
# O Fortuna (A Beat of Hope): arranjo.py -> WAV -> mp3 a −14 LUFS (pico −1 dB).  Uso: bash fazer.sh [versao]
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; PY="${RETRONATOR_PY:-$HOME/.local/share/clube-mega/venv/bin/python}"
V="${1:-v2}"; W="$RAIZ/saida/o-fortuna-$V.wav"
"$PY" -I "$D/${ARRANJO:-arranjo_v2.py}" "$W"
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(min(-14-float(j["input_i"]), -1-float(j["input_tp"])), 2))')
ffmpeg -nostdin -v error -y -i "$W" -af "volume=${ganho}dB" -b:a 256k -metadata title="A Beat of Fortuna" \
  -metadata artist="A Beat of Hope" -metadata composer="Carl Orff" "$RAIZ/saida/o-fortuna-$V.mp3"
echo "ganho ${ganho} dB -> $RAIZ/saida/o-fortuna-$V.mp3"
