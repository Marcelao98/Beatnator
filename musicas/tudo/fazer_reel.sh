#!/usr/bin/env bash
# Reel (Instagram, 9:16) da O Que o Trance Podia Ser: o violão, o verso 1 inteiro do Milton, a aceleração e o drop do riff.
# Uso: bash fazer_reel.sh [curto|longo] [versao]   -> ~/Vídeos/reels/6-tudo.mp4 (60 s) ou 6-tudo-longo.mp4 (75 s)
# Começa em 10,4 s (a voz entra em 11,0 s). O drop cai em 55,14 s, a 126 bpm:
#   curto = para depois de 8 compassos do drop (o riff inteiro, antes da linha B), em 70,36 s;
#   longo = o drop inteiro, 16 compassos, até a fita parar (85,58 s).
# O áudio sai do WAV com o mesmo ganho do fazer.sh (−14 LUFS, pico −1 dB). Modelo: 4-joy / 5-sonhos.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; V="$D/video"; cd "$V"
MODO="${1:-curto}"; W="$RAIZ/saida/tudo-${2:-v2}.wav"; SAIDA="$HOME/Vídeos/reels"
INI=10.4
if [ "$MODO" = longo ]; then FIM=85.58; NOME="6-tudo-longo"; SOME=0.03; else FIM=70.36; NOME="6-tudo"; SOME=0.06; fi
DUR=$(python3 -c "print(round($FIM-$INI, 3))")
B=/usr/share/fonts/google-noto/NotoSans-Bold.ttf; N=/usr/share/fonts/google-noto/NotoSans-Regular.ttf
texto() {  # fonte tamanho cor y texto  (com sombra)
  printf '%s\n' -font "$1" -pointsize "$2" -gravity north -fill 'rgba(0,0,0,0.8)' -annotate "+3+$(( $4 + 3 ))" "$5" \
    -fill "$3" -annotate "+0+$4" "$5"
}
mapfile -t T < <(
  texto "$B" 72 '#F6D46A' 308 'Tudo Que Você Podia Ser'
  texto "$N" 40 'rgba(255,255,255,0.95)' 440 'Clube da Esquina (1972)'
  texto "$N" 32 'rgba(255,255,255,0.82)' 502 'Lô Borges · Márcio Borges'
  texto "$B" 50 'rgba(255,255,255,0.95)' 1400 'A Beat of Hope'
  texto "$N" 36 'rgba(255,255,255,0.85)' 1482 'MPB virando eletrônica'
  texto "$B" 38 '#F6D46A' 1546 'voz: Milton Nascimento'
  texto "$N" 30 'rgba(255,255,255,0.78)' 1604 'gravação original · a pista sintetizada em Python'
)
magick \( arte.png -resize 1080x1920^ -gravity center -extent 1080x1920 -blur 0x40 -brightness-contrast -45x-10 \) \
  \( -size 1080x700 gradient:'rgba(0,0,0,0.75)-rgba(0,0,0,0)' \) -gravity north -composite \
  \( arte.png -filter Lanczos -resize 1080x \) -gravity center -composite \
  "${T[@]}" "$NOME.png"
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(min(-14-float(j["input_i"]), -1-float(j["input_tp"])), 2))')
ffmpeg -nostdin -v error -y -loop 1 -framerate 12 -i "$NOME.png" -ss "$INI" -t "$DUR" -i "$W" -map 0:v -map 1:a \
  -af "volume=${ganho}dB,afade=t=in:d=0.25,afade=t=out:st=$(python3 -c "print($DUR-$SOME)"):d=$SOME" \
  -c:v libx264 -tune stillimage -pix_fmt yuv420p -r 12 -movflags +faststart -c:a aac -b:a 256k -t "$DUR" "$NOME.mp4"
mkdir -p "$SAIDA"; mv "$NOME.png" "$NOME.mp4" "$SAIDA/"; echo "ganho ${ganho} dB, ${DUR} s -> $SAIDA/$NOME.mp4"
