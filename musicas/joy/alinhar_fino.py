"""Alinhamento FINO partitura ↔ gravação, pra a batida cair junto com o coro da gravação.
Base: o alinhamento grosso (alinhar.py: DTW de croma a 0,2 s), corrigido por âncoras manuais (compasso → s) onde ele se
perde. Refino: pra cada janela de 2 compassos, procura deslocamento (±0,5 s) e escala (±12 %) que fazem os ataques da
partitura (peso = nº de notas atacadas) caírem nos picos de onset da gravação; depois suaviza.
Uso: python alinhar_fino.py <gravacao.wav> <notas.json> <interpretacao.json> <saida.json> ['{"compasso": s, ...}']"""
import json, sys
import numpy as np, librosa
from scipy.ndimage import median_filter

ref, arq, grosso, saida = sys.argv[1:5]
ANCORAS = {int(k): v for k, v in json.loads(sys.argv[5]).items()} if len(sys.argv) > 5 else {}
SR, HOP = 22050, 220; FPS = SR / HOP
y, _ = librosa.load(ref, sr=SR, mono=True)
ON = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, lag=1, max_size=3)
ON = np.convolve(ON, np.hanning(5) / np.hanning(5).sum(), 'same'); ON /= np.percentile(ON, 99.5) + 1e-9

d = json.load(open(arq)); du = {int(k): v for k, v in d['duracoes'].items()}
ini = {}; b = 0
for n in sorted(du): ini[n] = b; b += du[n]
TOT = b; BARRAS = sorted(du)
ataques = {}
for p in d['pautas']:
    for n, t, dd, ms, l, e in p['notas']:
        k = round(ini[n] + t, 4); ataques[k] = ataques.get(k, 0) + len(ms)
AB = np.array(sorted(ataques)); AW = np.log1p(np.array([ataques[k] for k in AB]))

G = json.load(open(grosso)); gb, gs = np.array(G['batidas']), np.array(G['segundos'])
db = 20 * np.log10(librosa.feature.rms(y=y, hop_length=int(SR * 0.2))[0] + 1e-6); db -= db.max()
OFF = np.nonzero(db > -40)[0][0] * 0.2         # alinhar.py zera o tempo no 1º som
xs = list(gb); ys = list(gs + OFF)
if ANCORAS:   # as âncoras substituem o grosso por interpolação por partes (mantendo a forma do grosso entre elas)
    kb = sorted(ANCORAS); pts = [(0.0, ys[0])] + [(ini[k], ANCORAS[k]) for k in kb] + [(TOT, float(np.interp(TOT, xs, ys)))]
    novo = []
    for bb in xs:
        i = max(j for j in range(len(pts) - 1) if pts[j][0] <= bb or j == 0); i = min(i, len(pts) - 2)
        (b0, a0), (b1, a1) = pts[i], pts[i + 1]
        g0, g1, g = (float(np.interp(v, gb, gs + OFF)) for v in (b0, b1, bb))
        fr = (g - g0) / (g1 - g0) if g1 - g0 > 0.5 else (bb - b0) / (b1 - b0)
        novo.append(a0 + fr * (a1 - a0))
    ys = novo
def Tg(bb): return float(np.interp(bb, xs, ys))

DESL = np.arange(-0.5, 0.501, 0.01); ESC = np.arange(0.88, 1.121, 0.02)
res = {}
for i, n in enumerate(BARRAS[:-2]):
    b0, b1 = ini[n], ini[BARRAS[i + 2]]
    m = (AB >= b0) & (AB < b1)
    if m.sum() < 3: continue
    t0 = Tg(b0); rel = np.array([Tg(x) for x in AB[m]]) - t0; w = AW[m]
    melhor = (-1, 0, 1)
    for s in ESC:
        for dl in DESL:
            fr = ((t0 + dl + s * rel) * FPS).astype(int); ok = (fr >= 0) & (fr < len(ON))
            sc = float((ON[fr[ok]] * w[ok]).sum())
            if sc > melhor[0]: melhor = (sc, dl, s)
    base_sc = float((ON[np.clip(((t0 + rel) * FPS).astype(int), 0, len(ON) - 1)] * w).sum())
    res[n] = (melhor[1], melhor[0] / (w.sum() + 1e-9), base_sc / (w.sum() + 1e-9))
ns = sorted(res); dl = np.array([res[n][0] for n in ns]); conf = np.array([res[n][1] for n in ns])
dl_s = median_filter(dl, 5, mode='nearest')            # um compasso não pode pular sozinho
for n in ANCORAS:
    if n in ns: dl_s[ns.index(n)] = 0.0
inicio = {n: Tg(ini[n]) + float(np.interp(n, ns, dl_s)) for n in BARRAS}
fim = Tg(TOT) + float(dl_s[-1])
# força monotonia
v = [inicio[n] for n in BARRAS] + [fim]
for k in range(1, len(v)): v[k] = max(v[k], v[k - 1] + 0.05)
json.dump(dict(compassos=BARRAS, inicio=v[:-1], fim=v[-1], ini_batida={str(n): ini[n] for n in BARRAS},
               confianca={str(n): round(res[n][1], 3) for n in ns}, ganho={str(n): round(res[n][1] - res[n][2], 3) for n in ns}),
          open(saida, 'w'))
print(f'ok {saida}: desvio mediano {np.median(np.abs(dl_s)):.3f} s; confiança média {conf.mean():.2f}')
