#!/usr/bin/env bash
# Reel (Instagram, 9:16) da Sonhos Não Envelhecem (Letra): o trecho "porque se chamavam homens… sonhos não envelhecem"
# + a metralhadora + o grito + o drop 1, até a fita parar.  Uso: bash fazer_reel.sh [versao]   -> ~/Vídeos/reels/5-sonhos.mp4
# O corte começa no silêncio da voz antes da frase (43,6 s; a voz volta em 44,1 s) e acaba no silêncio da fita (102,5 s).
# O áudio sai do WAV com o mesmo ganho do fazer.sh (−14 LUFS, pico −1 dB), pra não comprimir duas vezes. Modelo: 4-joy.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$D/../.."; V="$D/video"; cd "$V"
W="$RAIZ/saida/clube2-letra-${1:-v2}.wav"; SAIDA="$HOME/Vídeos/reels"; NOME="5-sonhos"
INI=43.6; FIM=102.5; DUR=$(python3 -c "print($FIM-$INI)")
B=/usr/share/fonts/google-noto/NotoSans-Bold.ttf; N=/usr/share/fonts/google-noto/NotoSans-Regular.ttf
texto() {  # fonte tamanho cor y texto  (com sombra)
  printf '%s\n' -font "$1" -pointsize "$2" -gravity north -fill 'rgba(0,0,0,0.8)' -annotate "+3+$(( $4 + 3 ))" "$5" \
    -fill "$3" -annotate "+0+$4" "$5"
}
mapfile -t T < <(
  texto "$B" 74 '#F6D46A' 308 'Sonhos Não Envelhecem'
  texto "$N" 40 'rgba(255,255,255,0.95)' 440 'Clube da Esquina nº 2'
  texto "$N" 32 'rgba(255,255,255,0.82)' 502 'Milton Nascimento · Lô Borges · Márcio Borges'
  texto "$B" 50 'rgba(255,255,255,0.95)' 1400 'A Beat of Hope'
  texto "$N" 36 'rgba(255,255,255,0.85)' 1482 'MPB virando eletrônica'
  texto "$B" 38 '#F6D46A' 1546 'voz: Flávio Venturini'
  texto "$N" 30 'rgba(255,255,255,0.78)' 1604 'gravação original · a pista sintetizada em Python'
)
magick \( arte.webp -resize 1080x1920^ -gravity center -extent 1080x1920 -blur 0x40 -brightness-contrast -45x-10 \) \
  \( -size 1080x700 gradient:'rgba(0,0,0,0.75)-rgba(0,0,0,0)' \) -gravity north -composite \
  \( arte.webp -filter Lanczos -resize 1080x \) -gravity center -composite \
  "${T[@]}" "$NOME.png"
ganho=$(ffmpeg -nostdin -hide_banner -i "$W" -af loudnorm=I=-14:TP=-1:print_format=json -f null - 2>&1 |
  python3 -c 'import sys,json,re; j=json.loads(re.search(r"\{[^{}]*\}", sys.stdin.read()).group()); print(round(min(-14-float(j["input_i"]), -1-float(j["input_tp"])), 2))')
ffmpeg -nostdin -v error -y -loop 1 -framerate 12 -i "$NOME.png" -ss "$INI" -t "$DUR" -i "$W" -map 0:v -map 1:a \
  -af "volume=${ganho}dB,afade=t=in:d=0.25,afade=t=out:st=$(python3 -c "print($DUR-0.12)"):d=0.12" \
  -c:v libx264 -tune stillimage -pix_fmt yuv420p -r 12 -movflags +faststart -c:a aac -b:a 256k -t "$DUR" "$NOME.mp4"
mkdir -p "$SAIDA"; mv "$NOME.png" "$NOME.mp4" "$SAIDA/"; echo "ganho ${ganho} dB, ${DUR} s -> $SAIDA/$NOME.mp4"
