#!/usr/bin/env bash
# A voz do Milton (gravação original, Cais, Clube da Esquina, 1972) → dados/{gravacao,vocals,bass,drums,other}.wav. Fora do git.
# Fonte: o MP3 do álbum que já está no acervo do Retronator (165 s); separa com demucs (htdemucs, 4 stems).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d)"; mkdir -p "$D/dados"
SRC="${1:-$HOME/Repositórios/Retronator/acervo/1972-milton-nascimento-lo-borges-clube-da-esquina/02 Cais.mp3}"
ffmpeg -nostdin -v error -y -i "$SRC" -ar 44100 -ac 2 "$TMP/orig.wav"; cp "$TMP/orig.wav" "$D/dados/gravacao.wav"
"$VENV/demucs" -n htdemucs -o "$TMP/sep" "$TMP/orig.wav" >/dev/null 2>&1
for s in vocals bass drums other; do cp "$TMP/sep/htdemucs/orig/$s.wav" "$D/dados/$s.wav"; done
rm -rf "$TMP"; ls -la "$D/dados"
