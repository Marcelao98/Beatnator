#!/usr/bin/env bash
# Aqualung (versão curta): saida/aqualung-curta + video/arte.webp (a arte do aprendiz, 5:4, inteira) -> vídeo 1080p, 12 fps
# A arte fica à direita sem corte (o título já está nela); à esquerda, a mesma arte espelhada, desfocada e mais escura com os créditos.
# Uso: bash fazer_video.sh [versao]   (cópia em ~/Vídeos)
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; V="$D/video"; cd "$V"
MP3="$RAIZ/saida/aqualung-curta-${1:-v1}.mp3"; NOME="Aqualung - trance.mp4"
B=/usr/share/fonts/google-noto/NotoSans-Bold.ttf; N=/usr/share/fonts/google-noto/NotoSans-Regular.ttf
magick \( arte.webp -crop 45%x100%+0+0 +repage -resize 760x1080\! -flop -blur 0x28 -modulate 62 -background black -gravity west -extent 1920x1080 \) \
  \( arte.webp -filter Lanczos -resize x1080 \( -size 1080x90 gradient:black-white -rotate -90 -background white -gravity west -extent 1350x1080 \) -alpha off -compose CopyOpacity -composite \) \
  -compose over -gravity east -composite fundo.png      # a borda esquerda da arte se dissolve no fundo (a própria arte, espelhada e desfocada)
S="shadowcolor=black@0.8:shadowx=2:shadowy=2"
ffmpeg -nostdin -v error -y -i fundo.png -vf "\
drawtext=fontfile=$B:text='A Beat of Hope':x=50:y=60:fontsize=46:fontcolor=0xE8C39A:$S,\
drawtext=fontfile=$N:text='rock progressivo repensado':x=50:y=126:fontsize=27:fontcolor=white@0.8:$S,\
drawtext=fontfile=$N:text='como música eletrônica':x=50:y=162:fontsize=27:fontcolor=white@0.8:$S,\
drawtext=fontfile=$B:text='Jethro Tull':x=50:y=h-330:fontsize=58:fontcolor=0xF2A541:$S,\
drawtext=fontfile=$N:text='Aqualung (1971)':x=52:y=h-250:fontsize=34:fontcolor=white@0.92:$S,\
drawtext=fontfile=$N:text='trance · 136 bpm':x=52:y=h-200:fontsize=30:fontcolor=white@0.85:$S,\
drawtext=fontfile=$N:text='voz\: Ian Anderson':x=52:y=h-136:fontsize=26:fontcolor=white@0.75:$S,\
drawtext=fontfile=$N:text='guitarra do riff\: Martin Barre':x=52:y=h-100:fontsize=26:fontcolor=white@0.75:$S" capa.png
ffmpeg -nostdin -v error -y -loop 1 -framerate 12 -i capa.png -i "$MP3" -map 0:v -map 1:a -c:v libx264 -tune stillimage -crf 18 \
  -pix_fmt yuv420p -r 12 -movflags +faststart -c:a aac -b:a 256k -t "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$MP3")" "$NOME"
cp "$NOME" ~/Vídeos/ && echo "$V/$NOME (cópia em ~/Vídeos)"
