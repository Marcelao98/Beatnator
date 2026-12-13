"""A menor faixa possível com o motor: 8 compassos de trance em Lá menor (acordes genéricos, nada de música de ninguém).
Uso: python exemplos/primeira_batida.py batida.wav"""
import pathlib, sys
import numpy as np, soundfile as sf
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'motor'))
import sinte as S

BPM = 138; B = 60 / BPM                                  # B = duração de uma batida, em segundos
ACORDES = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)] * 2          # Lám  Fá  Dó  Sol
DUR = len(ACORDES) * 4 * B + 2
bumbo, baixo, arpejo, pad = (S.faixa(DUR) for _ in range(4)); kicks = []

for c, acorde in enumerate(ACORDES):
    t0 = c * 4 * B
    for m in acorde: S.somar(pad, S.nota_pad(m, 4 * B, 0.6, 0.2, 0.6), t0)
    for b in range(4):
        t = t0 + b * B; kicks.append(t)
        S.somar(bumbo, S.bumbo(), t); S.somar(bumbo, S.chimbal(True, 0.3), t + B / 2)
        for q in (1, 2, 3): S.somar(baixo, S.nota_baixo(acorde[0] - 24, B / 4 * 0.8), t + q * B / 4)   # o baixo "rolante"
        for q in range(4): S.somar(arpejo, S.nota_pluck(acorde[(b + q) % 3] + 12, 0.5, 0.15), t + q * B / 4, pan=0.4 * (-1) ** q)

nivel = lambda x, g: g * x / np.abs(x).max()
mix = nivel(bumbo, 0.9) + S.sidechain(nivel(baixo, 0.5), kicks, 0.8, 0.08) + S.sidechain(nivel(pad, 0.35), kicks) \
    + S.reverb(nivel(arpejo, 0.12), 2.5) * 0.5 + nivel(arpejo, 0.3)
sf.write(sys.argv[1], S.master(mix) * 0.9, S.SR); print('pronto:', sys.argv[1], f'{DUR:.1f} s')
