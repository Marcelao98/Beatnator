#!/usr/bin/env bash
# God-Shattering Beat (epic hard trance + rave): arranjo_v3.py, com a voz da original (antes: separar_voz.sh; v1/v2: ARRANJO=arranjo.py / arranjo_v2.py) -> WAV -> mp3 a −14 LUFS (pico −1 dB).  Uso: bash fazer.sh [versao]
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; PY="${RETRONATOR_PY:-$HOME/.local/share/clube-mega/venv/bin/python}"
V="${1:-v3}"; W="$RAIZ/saida/god-shattering-$V.wav"
"$PY" -I "$D/${ARRANJO:-arranjo_v3.py}" "$W"
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(min(-14-float(j["input_i"]), -1-float(j["input_tp"])), 2))')
ffmpeg -nostdin -v error -y -i "$W" -af "volume=${ganho}dB" -b:a 256k -metadata title="God-Shattering Beat" \
  -metadata artist="A Beat of Hope" -metadata composer="Takeru Kanazaki (Fire Emblem: Three Houses)" "$RAIZ/saida/god-shattering-$V.mp3"
echo "ganho ${ganho} dB -> $RAIZ/saida/god-shattering-$V.mp3"
