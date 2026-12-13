"""Grade de batidas da gravação do Verdi (Met, Nézet-Séguin; dados/verdi.wav) → dados/batidas-verdi.json, do c. 1 ao
c. 54 (212 batidas: a parte furiosa; o pp depois do c. 54 não entra no mashup). Mesmo método da grade do Mozart
(../dies-irae-mozart/batidas.py): programação dinâmica com a CONTA da partitura (../dies-irae/dados/partes.json) presa
em âncoras — os quatro martelos do c. 1–2 e as entradas do coro depois de pausa (c. 3+2, 13+2, 21, 46) — e cada batida
onde a força de ataque é maior, pagando por sair do andamento (0,372 s). Passo livre até 0,9 s por causa do rall. do
c. 44.  'lisa'[k] = segundo da batida k (k = 0 é o 1º martelo).  Uso: python batidas_verdi.py"""
import json, pathlib
import numpy as np, soundfile as sf, librosa
from scipy.ndimage import gaussian_filter1d
AQUI = pathlib.Path(__file__).parent; D = AQUI / 'dados'
P = {p['nome']: p['notas'] for p in json.load(open(AQUI.parent / 'dies-irae/dados/partes.json'))['pautas']}
NB = 212; HOP = 256; FS = 22050 / HOP; P0 = 0.372; LAMB = 60.0
ANC = {0: 7.60, 2: 8.35, 4: 9.08, 6: 9.80, 10: 11.27, 50: 26.24, 80: 37.63, 180: 78.77}
att = {}
for nome, notas in P.items():
    for c, pos, d, ms, lig, ex in notas:
        if not lig and not ex.get('trem') and (nome != 'Piano E'): att[(c - 1) * 4 + pos] = att.get((c - 1) * 4 + pos, 0) + 1
x, sr = sf.read(str(D / 'verdi.wav'), dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
v, srv = sf.read(str(D / 'verdi-coro.wav'), dtype='float32'); v = librosa.resample(v.mean(1), orig_sr=srv, target_sr=22050)
oe = librosa.onset.onset_strength(y=y, sr=22050, hop_length=HOP); ov = librosa.onset.onset_strength(y=v, sr=22050, hop_length=HOP)
NF = min(len(oe), len(ov)); O = gaussian_filter1d(oe[:NF] / oe.mean() + 1.5 * ov[:NF] / ov.mean(), 1.2)
passos = np.arange(int(0.27 * FS), int(0.9 * FS) + 1); pen = LAMB * np.log(passos / FS / P0) ** 2
NEG = -1e9; S = np.full((NB + 1, NF), NEG); V = np.zeros((NB + 1, NF), dtype=np.int32); fr = np.arange(NF)
def local(k):
    s = (1 + 0.5 * min(4, att.get(k, 0))) * O
    if k in ANC: s = np.where(np.abs(fr / FS - ANC[k]) <= 0.15, s, NEG)
    return s
S[0] = local(0)
for k in range(1, NB + 1):
    cand = np.full((len(passos), NF), NEG)
    for i, p in enumerate(passos): cand[i, p:] = S[k - 1, :-p] - pen[i]
    V[k] = passos[np.argmax(cand, 0)]; S[k] = np.max(cand, 0) + local(k)
f = int(np.argmax(S[NB])); bruta = np.zeros(NB + 1)
for k in range(NB, -1, -1): bruta[k] = f / FS; f -= V[k, f]
k = np.arange(NB + 1); lisa = np.empty(NB + 1)
for i in k:
    j = k[max(0, i - 2):i + 3]; lisa[i] = np.polyval(np.polyfit(j - i, bruta[j], 2), 0)
lisa[:8] = bruta[:8]                                                 # os martelos ficam onde foram medidos
json.dump({'bruta': [round(float(v), 4) for v in bruta], 'lisa': [round(float(v), 4) for v in lisa]}, open(D / 'batidas-verdi.json', 'w'))
print('c.1 em', round(lisa[0], 2), 's; c.54 em', round(lisa[-1], 2), 's; passo mín/máx (ms):', round(1000 * np.diff(lisa).min()), round(1000 * np.diff(lisa).max()))
print('âncoras:', {a: (t, round(float(lisa[a]), 2)) for a, t in ANC.items()})
for c in range(0, 53, 2): print(f'c.{c + 1:2d} {lisa[c * 4]:6.2f} s  {60 * 8 / (lisa[min(NB, c * 4 + 8)] - lisa[c * 4]):5.1f} bpm', end=' |' if c % 4 == 0 else '\n')
def nota(d): return sum(min(4, w) * O[min(NF - 1, int((np.interp(q, k, lisa) + d) * FS))] for q, w in att.items() if q <= NB)
print('\nataques da partitura: na grade', round(nota(0)), '| ¼ depois', round(nota(0.093)), '| ½ depois', round(nota(0.186)), '| ½ antes', round(nota(-0.186)))
print('passos > 480 ms:', [(int(i), round(float(s) * 1000)) for i, s in enumerate(np.diff(lisa)) if s > 0.48])
