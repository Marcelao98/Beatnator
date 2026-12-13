#!/usr/bin/env bash
# Pelo Amor de Deus (acid house: ritmo + 303 dobrando o baixo da banda): arranjo.py -> WAV -> mp3 a −14 LUFS (ganho + limitador em −1 dB, pro disco ficar nivelado).  Uso: bash fazer.sh [versao]
# Antes, uma vez: bash separar_voz.sh (gravação + stems, fora do git); dados/batidas.json (batidas.py) e harmonia.json (harmonia.py) vêm no git.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; PY="${RETRONATOR_PY:-$HOME/.local/share/clube-mega/venv/bin/python}"
V="${1:-v1}"; W="$RAIZ/saida/pelo-amor-de-deus-$V.wav"
[ -n "${SO_MP3:-}" ] || "$PY" -I "$D/${ARRANJO:-arranjo.py}" "$W"   # SO_MP3=1 refaz só o mp3
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(-14-float(j["input_i"]), 2))')
ffmpeg -nostdin -v error -y -i "$W" -af "volume=${ganho}dB,alimiter=limit=0.89:level=disabled:attack=3:release=60" -b:a 256k -metadata title="Pelo Amor de Deus (acid house)" \
  -metadata artist="A Beat of Hope" -metadata composer="Milton Nascimento / Fernando Brant (Clube da Esquina)" "$RAIZ/saida/pelo-amor-de-deus-$V.mp3"
echo "ganho ${ganho} dB -> $RAIZ/saida/pelo-amor-de-deus-$V.mp3"
