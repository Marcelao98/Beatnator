#!/usr/bin/env bash
# Põe a trilha no vídeo do aprendiz (a imagem dele intacta, só o áudio trocado).  Uso: bash fazer_video.sh [versao]
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; V="${1:-v1}"
ORIG="${VIDEO_ORIGINAL:-$HOME/Downloads/A Profecia da Grande Aurora/video.mp4}"
SAI="$D/video/A Profecia da Grande Aurora.mp4"
mkdir -p "$D/video"
ffmpeg -nostdin -v error -y -i "$ORIG" -i "$RAIZ/saida/aurora-$V.mp3" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k \
  -af apad -shortest -metadata title="A Profecia da Grande Aurora" -movflags +faststart "$SAI"
cp "$SAI" "$HOME/Vídeos/"
echo "-> $SAI (cópia em ~/Vídeos)"
