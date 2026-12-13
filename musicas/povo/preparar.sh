#!/bin/bash
# Prepara os dados do mashup (não ficam no git): a gravação do Les Misérables, a voz separada, a voz 8ª abaixo,
# e os dois pedaços do drop 3 da A Beat of Freedom (saida/tambores-v5.wav, a versão aprovada) pro bloco de remix.
set -e; cd "$(dirname "$0")"; mkdir -p dados; V=$HOME/.local/share/clube-mega/venv/bin
[ -f dados/gravacao.wav ] || $V/yt-dlp -x --audio-format wav -o 'dados/gravacao.%(ext)s' 'https://www.youtube.com/watch?v=3hCm5lK2dBU'
[ -f dados/vocals.wav ] || { $V/demucs --two-stems vocals -o /tmp/povo-demucs dados/gravacao.wav; cp /tmp/povo-demucs/htdemucs/gravacao/vocals.wav dados/vocals.wav; cp /tmp/povo-demucs/htdemucs/gravacao/no_vocals.wav dados/banda.wav; }
[ -f dados/vocals-8vb.wav ] || ffmpeg -nostdin -v error -y -i dados/vocals.wav -af "rubberband=pitch=0.5:formant=preserved:transients=smooth" dados/vocals-8vb.wav
# o drop 3 (166 bpm) começa em 194.9314 s: compassos 0–16 como estão; compassos 24–40 (+ a cauda) esticados pra 176 bpm
ffmpeg -nostdin -v error -y -ss 194.9314 -t 23.1325 -i ../../saida/tambores-v5.wav dados/freedom-r1.wav
ffmpeg -nostdin -v error -y -ss $($V/python -c "print(194.9314 + 24*4*60/166)") -t 26.6 -i ../../saida/tambores-v5.wav -af "rubberband=tempo=1.060241:transients=crisp:pitchq=quality" dados/freedom-r2.wav
# depois: python harmonia.py (a grade de batidas, dados/batidas.json, já está no repositório)
