#!/usr/bin/env bash
# Aqualung curta (trance): arranjo.py -> WAV -> mp3 a −14 LUFS (ganho + limitador em −1 dB).  Uso: bash fazer.sh [versao]
# Antes, uma vez: bash ../aqualung/separar_voz.sh (os stems são os da versão longa).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; PY="${RETRONATOR_PY:-$HOME/.local/share/clube-mega/venv/bin/python}"
V="${1:-v1}"; W="$RAIZ/saida/aqualung-curta-$V.wav"
[ -n "${SO_MP3:-}" ] || "$PY" -I "$D/${ARRANJO:-arranjo.py}" "$W"   # SO_MP3=1 refaz só o mp3
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(-14-float(j["input_i"]), 2))')
ffmpeg -nostdin -v error -y -i "$W" -af "volume=${ganho}dB,alimiter=limit=0.89:level=disabled:attack=3:release=60" -b:a 256k -metadata title="Aqualung (trance, versão curta)" \
  -metadata artist="A Beat of Hope" -metadata composer="Ian Anderson / Jennie Anderson (Jethro Tull, 1971)" "$RAIZ/saida/aqualung-curta-$V.mp3"
echo "ganho ${ganho} dB -> $RAIZ/saida/aqualung-curta-$V.mp3"
