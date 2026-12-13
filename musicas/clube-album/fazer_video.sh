#!/usr/bin/env bash
# O Clube da Esquina inteiro num vídeo só: as 21 faixas de faixas.txt (arquivo em saida/|título|estilo|nome no canal),
# coladas na ordem do disco, com a arte parada (video/arte.webp, a arte dele) e os títulos. Escreve também o
# descricao-youtube.txt com o minuto em que cada faixa começa.  Uso: bash fazer_video.sh   (cópia em ~/Vídeos)
# A faixa 11 é a nº 2 SEM letra (o vocalise do Milton, como no disco); a com letra do Flávio fica de fora.
# Cais está aprovada a −16,3 LUFS e o resto do disco a −14: só aqui, na colagem, ela ganha +2,3 dB com limitador.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; V="$D/video"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
NOME="Clube da Esquina (1972) em música eletrônica - álbum completo.mp4"
B=/usr/share/fonts/google-noto/NotoSans-Bold.ttf; N=/usr/share/fonts/google-noto/NotoSans-Regular.ttf
i=0; t=0; : > "$T/lista.txt"; : > "$T/cap.txt"
while IFS='|' read -r arq tit est nome; do
  i=$((i + 1)); w="$T/$(printf %02d $i).wav"; af=anull
  [ "$arq" = cais-v1 ] && af="volume=2.3dB,alimiter=limit=0.89:level=disabled:attack=3:release=60"
  ffmpeg -nostdin -v error -y -i "$RAIZ/saida/$arq.mp3" -af "$af" -ar 44100 -ac 2 "$w"
  echo "file '$w'" >> "$T/lista.txt"
  s=${t%.*}; s=${s:-0}; if [ "$s" -ge 3600 ]; then m=$(printf '%d:%02d:%02d' $((s / 3600)) $((s % 3600 / 60)) $((s % 60))); else m=$(printf '%d:%02d' $((s / 60)) $((s % 60))); fi
  echo "$m $(printf %02d $i) $tit ($est)${nome:+ — \"$nome\"}" >> "$T/cap.txt"
  t=$(python3 -c "print($t + $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$w"))")
done < "$D/faixas.txt"
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$T/lista.txt" -c copy "$T/album.wav"
{ cat <<'X'
Clube da Esquina (1972) em música eletrônica — álbum completo

O disco de Milton Nascimento e Lô Borges inteiro, as 21 faixas na ordem, cada uma repensada no estilo eletrônico que
o andamento e o jeito da gravação pedem: trance, house, trip-hop, breakbeat, drum and bass, psytrance, ambiente.
As vozes são as da gravação original e nunca foram esticadas nem aceleradas: a pista segue a gravação batida por
batida. As batidas e os sintetizadores foram escritos em Python; as vozes e parte da banda foram separadas do disco
com demucs. Canal sem fim lucrativo: é uma homenagem.

X
cat "$T/cap.txt"; cat <<'X'

Álbum original: Clube da Esquina (Milton Nascimento e Lô Borges, EMI-Odeon, 1972). Composições de Milton Nascimento,
Lô Borges, Márcio Borges, Fernando Brant, Ronaldo Bastos, Carmelo Larrea (Dos Cruces) e Monsueto Menezes e Ayrton
Amorim (Me Deixa em Paz). Vozes: Milton Nascimento, Lô Borges e Alaíde Costa (gravação original).
X
} > "$D/descricao-youtube.txt"
cd "$V"; magick arte.webp -filter Lanczos -resize 1920x1080^ -gravity center -extent 1920x1080 fundo.png
ffmpeg -nostdin -v error -y -i fundo.png -vf "\
drawbox=x=0:y=0:w=iw:h=150:color=black@0.35:t=fill,drawbox=x=0:y=ih-250:w=iw:h=250:color=black@0.45:t=fill,\
drawtext=fontfile=$B:text='A Beat of Hope':x=60:y=40:fontsize=40:fontcolor=white@0.92:shadowcolor=black@0.7:shadowx=3:shadowy=3,\
drawtext=fontfile=$N:text='música repensada como música eletrônica · álbum completo':x=60:y=92:fontsize=26:fontcolor=white@0.78:shadowcolor=black@0.7:shadowx=2:shadowy=2,\
drawtext=fontfile=$B:text='Clube da Esquina':x=60:y=h-214:fontsize=76:fontcolor=0xF6D46A:shadowcolor=black@0.85:shadowx=4:shadowy=4,\
drawtext=fontfile=$N:text='Milton Nascimento e Lô Borges (1972) · as 21 faixas em música eletrônica':x=62:y=h-118:fontsize=32:fontcolor=white@0.9:shadowcolor=black@0.8:shadowx=2:shadowy=2,\
drawtext=fontfile=$N:text='vozes da gravação original · o resto sintetizado em Python':x=62:y=h-70:fontsize=26:fontcolor=white@0.75:shadowcolor=black@0.8:shadowx=2:shadowy=2" capa.png
ffmpeg -nostdin -v error -y -loop 1 -framerate 2 -i capa.png -i "$T/album.wav" -map 0:v -map 1:a -c:v libx264 -tune stillimage \
  -pix_fmt yuv420p -r 2 -movflags +faststart -c:a aac -b:a 256k -t "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$T/album.wav")" "$NOME"
cp "$NOME" ~/Vídeos/ && echo "$V/$NOME (cópia em ~/Vídeos)"
