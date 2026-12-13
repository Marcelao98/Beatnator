#!/usr/bin/env bash
# A Beat of Freedom: saida/tambores + video/arte.webp (a arte dele, FREEDOM.webp) -> vídeo 1080p, só a arte + títulos, 12 fps
# Uso: bash fazer_video.sh [versao]   (cópia em ~/Vídeos)
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; V="$D/video"; cd "$V"
MP3="$RAIZ/saida/tambores-${1:-v5}.mp3"; NOME="A Beat of Freedom.mp4"
B=/usr/share/fonts/google-noto/NotoSans-Bold.ttf; N=/usr/share/fonts/google-noto/NotoSans-Regular.ttf
magick arte.webp -filter Lanczos -resize 1920x1080^ -gravity center -extent 1920x1080 fundo.png
ffmpeg -nostdin -v error -y -i fundo.png -vf "\
drawbox=x=0:y=0:w=iw:h=150:color=black@0.35:t=fill,drawbox=x=0:y=ih-250:w=iw:h=250:color=black@0.45:t=fill,\
drawtext=fontfile=$B:text='A Beat of Hope':x=60:y=40:fontsize=40:fontcolor=white@0.92:shadowcolor=black@0.7:shadowx=3:shadowy=3,\
drawtext=fontfile=$N:text='percussão de pedrada + rave + trance · 144, 154 e 166 bpm · com os canhões de Tchaikovsky':x=60:y=92:fontsize=26:fontcolor=white@0.78:shadowcolor=black@0.7:shadowx=2:shadowy=2,\
drawtext=fontfile=$B:text='A Beat of Freedom':x=60:y=h-214:fontsize=76:fontcolor=0xFFD86B:shadowcolor=black@0.85:shadowx=4:shadowy=4,\
drawtext=fontfile=$N:text='Kohei Tanaka · One Piece, Drums of Liberation':x=62:y=h-118:fontsize=32:fontcolor=white@0.9:shadowcolor=black@0.8:shadowx=2:shadowy=2,\
drawtext=fontfile=$N:text='tambores lidos da partitura · sintetizado em Python':x=62:y=h-70:fontsize=26:fontcolor=white@0.75:shadowcolor=black@0.8:shadowx=2:shadowy=2" capa.png
ffmpeg -nostdin -v error -y -loop 1 -framerate 12 -i capa.png -i "$MP3" -map 0:v -map 1:a -c:v libx264 -tune stillimage \
  -pix_fmt yuv420p -r 12 -movflags +faststart -c:a aac -b:a 256k -t "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$MP3")" "$NOME"
cp "$NOME" ~/Vídeos/ && echo "$V/$NOME (cópia em ~/Vídeos)"
