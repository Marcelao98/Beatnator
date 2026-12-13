"""Só as vozes da intro dos Tambores da Liberdade, sem música: duas pessoas conversando.
Fala natural do Kokoro (pt-br, local; vozes/kokoro) e a versão SUSSURRADA: o timbre da fala (envelope espectral)
aplicado em ruído, que é o que um sussurro é — sem altura nenhuma, só ar e articulação.
Uso: python vozes.py <prefixo de saída>  → <prefixo>-sussurro.wav e <prefixo>-natural.wav"""
import pathlib, sys, wave
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
import fala as F

#        quem, texto, velocidade, pausa depois (s), ganho
FALAS = [('A', 'Ei.', 0.95, 1.3, 1.0),
         ('B', 'O que foi, cara?', 1.05, 0.9, 1.0),
         ('A', 'Ei... cê tá escutando isso?', 1.05, 0.8, 1.0),
         ('B', 'Isso o quê?', 1.1, 0.6, 1.0),
         ('A', 'Os tambores.', 0.95, 0.9, 1.0),
         ('B', 'O quê? Cê tá louco?', 1.1, 0.6, 1.0),
         ('A', 'Sim, cara. Os tambores.', 1.0, 1.0, 1.1),
         ('A', 'Os tambores...', 0.85, 0.9, 1.2),
         ('A', 'Você está escutando os tambores da liberdade?', 0.95, 1.5, 1.5)]
QUEM = {'A': ('pm_alex', -0.3, 1.0), 'B': ('pm_santa', 0.3, 0.92)}
for modo in ('sussurro', 'natural'):
    partes = []; t = 0.5
    for quem, txt, vel, pausa, g in FALAS:
        voz, pan, form = QUEM[quem]
        x = F.falar(txt, voz, vel, sussurrar=modo == 'sussurro', formante=form)
        partes.append((t, x, pan, g)); t += len(x) / S.SR + pausa
    mix = S.faixa(t + 2)
    for t0, x, pan, g in partes: S.somar(mix, x, t0, pan, g)
    mix = S.hp(mix, 120 if modo == 'sussurro' else 70)
    mix = mix + 0.12 * S.reverb(mix, 1.4, escuro=5000)
    mix = mix / np.abs(mix).max() * 0.9
    w = wave.open(f'{sys.argv[1]}-{modo}.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
    print(modo, f'{t:.1f} s')
