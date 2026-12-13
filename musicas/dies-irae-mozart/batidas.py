"""Grade de batidas da gravação do Abbado (Dies irae, Mozart) → dados/batidas.json.
O maestro respira (139–151 bpm) e o beat_track do librosa conta 2 batidas a mais até o c. 53; o DTW de croma com a
partitura acerta a conta mas treme demais (a harmonia muda devagar). Então: programação dinâmica própria, com a CONTA
da partitura (68 c. de 4/4 = 272 batidas) presa em âncoras:
 - âncoras = as entradas do coro depois de pausa (c. 1, 10, 22, 31, 57+1), o fim do coro (c. 65+1) e o penúltimo
   acorde (c. 68), medidas no stem do coro / na mistura; cada uma com folga de ±0,2 s;
 - entre elas, cada batida cai onde a força de ataque é maior (mistura + 1,5 × stem do coro; peso maior nas batidas em
   que o coro ou os tímpanos atacam na partitura), pagando λ·ln²(intervalo/0,413 s) por sair do andamento;
 - depois regressão quadrática local (±3 batidas) pra tirar o tremido do quadro (11,6 ms).
'lisa'[k] = segundo da batida k (k = 0 é o 1º tempo do c. 1; 272 = fim do c. 68).  Uso: python batidas.py"""
import json, pathlib
import numpy as np, soundfile as sf, librosa
from scipy.ndimage import gaussian_filter1d
AQUI = pathlib.Path(__file__).parent; D = AQUI / 'dados'
P = json.load(open(D / 'notas.json')); NB = 272; HOP = 256; FS = 22050 / HOP; P0 = 0.413; LAMB = 100.0
ANC = {0: 2.28, 36: 17.2, 84: 36.96, 120: 52.17, 225: 95.97, 257: 109.1, 268: 113.62}
att = {}
for p in P['pautas']:
    if p['nome'] in ('S', 'A', 'T', 'B', 'Timp'):
        for c, pos, d, ms, lig, *_ in p['notas']:
            if not lig: att[(c - 1) * 4 + pos] = att.get((c - 1) * 4 + pos, 0) + 1
x, sr = sf.read(str(D / 'gravacao.wav'), dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
v, srv = sf.read(str(D / 'vocals.wav'), dtype='float32'); v = librosa.resample(v.mean(1), orig_sr=srv, target_sr=22050)   # (48 kHz × 44,1 kHz)
oe = librosa.onset.onset_strength(y=y, sr=22050, hop_length=HOP); ov = librosa.onset.onset_strength(y=v, sr=22050, hop_length=HOP)
NF = min(len(oe), len(ov)); O = gaussian_filter1d(oe[:NF] / oe.mean() + 1.5 * ov[:NF] / ov.mean(), 1.2)
passos = np.arange(int(0.30 * FS), int(0.56 * FS) + 1); pen = LAMB * np.log(passos / FS / P0) ** 2
NEG = -1e9; S = np.full((269, NF), NEG); V = np.zeros((269, NF), dtype=np.int32); fr = np.arange(NF)
def local(k):
    s = (1 + 0.5 * att.get(k, 0)) * O
    if k in ANC: s = np.where(np.abs(fr / FS - ANC[k]) <= 0.2, s, NEG)
    return s
S[0] = local(0)
for k in range(1, 269):
    cand = np.full((len(passos), NF), NEG)
    for i, p in enumerate(passos): cand[i, p:] = S[k - 1, :-p] - pen[i]
    V[k] = passos[np.argmax(cand, 0)]; S[k] = np.max(cand, 0) + local(k)
f = int(np.argmax(S[268])); bruta = np.zeros(NB + 1)
for k in range(268, -1, -1): bruta[k] = f / FS; f -= V[k, f]
for k in range(269, NB + 1): bruta[k] = bruta[268] + (k - 268) * (bruta[268] - bruta[264]) / 4
k = np.arange(NB + 1); lisa = np.empty(NB + 1)
for i in k:
    j = k[max(0, i - 3):i + 4]; lisa[i] = np.polyval(np.polyfit(j - i, bruta[j], 2), 0)
json.dump({'bruta': [round(float(v), 4) for v in bruta], 'lisa': [round(float(v), 4) for v in lisa]}, open(D / 'batidas.json', 'w'))
print('c.1 em', round(lisa[0], 2), 's; fim do c.68 em', round(lisa[-1], 2), 's; passo mín/máx (ms):', round(1000 * np.diff(lisa).min()), round(1000 * np.diff(lisa).max()),
      '; desvio bruta × lisa máx', round(1000 * float(np.abs(bruta - lisa).max())), 'ms')
print('âncoras:', {a: (t, round(float(lisa[a]), 2)) for a, t in ANC.items()})
for c in range(0, 68, 4): print(f'c.{c + 1:2d} {lisa[c * 4]:6.2f} s  {60 * 16 / (lisa[min(NB, c * 4 + 16)] - lisa[c * 4]):5.1f} bpm')
def nota(d): return sum(w * O[min(NF - 1, int((np.interp(q, k, lisa) + d) * FS))] for q, w in att.items() if q <= 268)
print('ataques do coro/tímpano: na grade', round(nota(0)), '| ¼ de batida depois', round(nota(0.103)), '| ½ depois', round(nota(0.206)), '| ½ antes', round(nota(-0.206)))
