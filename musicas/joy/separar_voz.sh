#!/usr/bin/env bash
# As vozes da gravação da LSO/Pappano → dados/voz-original.wav + dados/orquestra.wav + dados/gravacao-22k.wav (fora do git).
# Baixa do YouTube e separa com demucs EM PEDAÇOS de 5 min (24 min inteiros não cabem nos 7 GB de RAM), com 10 s de
# sobreposição e emenda em rampa. Depois: alinhar.py → alinhar_fino.py (com dados/ancoras.json) → batidas.py.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; VENV="$HOME/.local/share/clube-mega/venv/bin"; TMP="$(mktemp -d -p "$HOME")"
"$VENV/yt-dlp" -q --no-playlist -x --audio-format wav -o "$TMP/orig.%(ext)s" "https://www.youtube.com/watch?v=fzyO3fLV5O0"
for i in 0 1 2 3 4; do ffmpeg -nostdin -v error -y -ss $((i*290)) -t 300 -i "$TMP/orig.wav" "$TMP/p$i.wav"
  "$VENV/demucs" -n htdemucs --two-stems vocals -o "$TMP/sep" "$TMP/p$i.wav" >/dev/null 2>&1; done
"$VENV/python" - "$TMP" "$D/dados" <<'PY'
import sys, numpy as np, soundfile as sf
tmp, dst = sys.argv[1:3]; SR = 44100; N = int(1440 * SR)
for stem, nome in (('vocals', 'voz-original'), ('no_vocals', 'orquestra')):
    out = np.zeros((N, 2), np.float32); w = np.zeros(N, np.float32)
    for i in range(5):
        x, _ = sf.read(f'{tmp}/sep/htdemucs/p{i}/{stem}.wav', dtype='float32'); a = i * 290 * SR; n = min(len(x), N - a)
        f = np.ones(n, np.float32); X = 10 * SR
        if i > 0: f[:X] = np.linspace(0, 1, X)
        if i < 4: f[-X:] = np.linspace(1, 0, X)
        out[a:a + n] += x[:n] * f[:, None]; w[a:a + n] += f
    k = int(np.nonzero(w)[0][-1]) + 1; sf.write(f'{dst}/{nome}.wav', out[:k] / np.maximum(w[:k], 1e-6)[:, None], SR)
PY
ffmpeg -nostdin -v error -y -i "$TMP/orig.wav" -ac 1 -ar 22050 "$D/dados/gravacao-22k.wav"
rm -rf "$TMP"; echo ok
