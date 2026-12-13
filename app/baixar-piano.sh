#!/usr/bin/env bash
# Baixa as amostras do piano (Salamander Grand Piano, de Alexander Holm, CC BY 3.0, na versão reduzida do Tone.js)
# para public/piano/. Sem elas o som "Piano" não carrega; os outros timbres são sintetizados e não precisam de nada.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)/public/piano"; mkdir -p "$D"
for n in A2 A3 A4 A5 A6 C2 C3 C4 C5 C6 C7 Ds2 Ds3 Ds4 Ds5 Ds6 Fs2 Fs3 Fs4 Fs5 Fs6; do
  [ -s "$D/$n.mp3" ] || curl -sfL "https://tonejs.github.io/audio/salamander/$n.mp3" -o "$D/$n.mp3"
done
echo "piano pronto em $D"
