#!/usr/bin/env bash
# Trance das Bananas: baixa as fontes. Ficam fora do git.  Uso: bash preparar.sh
#  - dados/tema.wav: "Donkey Kong Country Theme Restored to HD" (youtube Xqf8jID9TsE, canal TerraBlue). Serve só pra
#    A abertura da faixa é essa gravação, como ela é (os primeiros 13,5 s); o resto do tema é tocado no sintetizador.
#  - dados/macacos.wav: "Monkey Sounds Oo Oo Ah Ah" (youtube lE4tA2DfRsc, canal Relaxing Animals). Os gritos entram
#    recortados, na velocidade em que foram gravados.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"; mkdir -p "$D/dados"
baixa() { [ -f "$D/dados/$1.wav" ] || { "$VENV/yt-dlp" -q --no-warnings --no-playlist -x --audio-format wav -o "$TMP/$1.%(ext)s" "https://www.youtube.com/watch?v=$2"
  ffmpeg -nostdin -v error -y -i "$TMP/$1.wav" -t "$3" -ar 44100 -ac "$4" "$D/dados/$1.wav"; }; }
baixa tema Xqf8jID9TsE 240 1
baixa macacos lE4tA2DfRsc 600 1
# a bicharada (v2): gorilas, chimpanzés, macacos e bugios. Canal de cada um na descricao-youtube.txt
baixa gorila1 XcNA4oSd5FY 80 1
baixa gorila2 FvpCY5DyLR0 30 1
baixa chimpa1 KcwKD2ayIAs 45 1
baixa chimpa2 OBBD0XDrKlI 30 1
baixa uhah1 6ca165MAs0A 12 1
baixa uhah2 oCX-a1r1Gzk 12 1
baixa uhah3 HtWBXG4TPqs 8 1
baixa bugio He5fcfX8yb4 30 1
# v3: muito mais vozes diferentes
baixa chimpa3 Stpl-99JCTc 45 1
baixa chimpa4 DJqFX2BZt1I 55 1
baixa gorila3 KInqRg-JIdA 30 1
baixa gibao1 1PZC1Sz9XFM 25 1
baixa gibao2 wIYkC4M44-Q 22 1
baixa babuino1 za839cpwUh0 20 1
baixa babuino2 EzW2bb92850 20 1
baixa orango cRJoooWf5vU 45 1
baixa prego zdohH2RPhcs 75 1
baixa guincho 4tPeXqIjupk 18 1
baixa peito _7AC_S6JYP4 50 1
baixa mandril ttYkx5hFwOs 35 1
baixa bando u1CXf6TW5kU 35 1
rm -rf "$TMP"; ls -la "$D/dados"
