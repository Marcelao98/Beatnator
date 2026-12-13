"""Grade de batidas (semínimas) da Aqualung → dados/batidas.json. A contagem vem da partitura (transcrição do Andy Aledort,
com as repetições abertas); o que se procura na gravação é só ONDE cada semínima cai (programação dinâmica nos ataques).
Uso: python batidas.py"""
import json, pathlib, numpy as np, librosa
D = pathlib.Path(__file__).parent / 'dados'; SR = 22050; H = 128
# (nome, semínimas, duração esperada da semínima, início aproximado na gravação)
L, R = 60 / 62, 60 / 181
PARTES = [('riff', 8, 1.0, 5.0), ('chorus1', 56, L, 12.98), ('verso1', 72, L, 67.5), ('verso2', 216, R, 138.3), ('interl', 64, R, 210.5),
          ('solo', 144, R, 231.5), ('verso3', 36, L, 279.5), ('riff2', 8, 1.0, 315.0), ('chorus2', 56, L, 323.0), ('coda', 18, 1.0, 377.5)]
FIM = 396.0
S = {s: librosa.load(str(D / f'{s}.wav'), sr=SR, mono=True)[0] for s in ('bass', 'drums', 'other')}
def on(x): o = librosa.onset.onset_strength(y=x, sr=SR, hop_length=H); return np.minimum(o / (np.percentile(o, 98) + 1e-6), 1.5)
oe = on(sum(S.values())) + 0.7 * on(S['drums']) + 0.5 * on(S['bass'])
oe = np.convolve(oe, np.hanning(7) / np.hanning(7).sum(), 'same'); F = len(oe); fps = SR / H
alvo = []; prior = []; ini = {}
for i, (n, q, d, t0) in enumerate(PARTES):
    t1 = PARTES[i + 1][3] if i + 1 < len(PARTES) else FIM; ini[n] = len(alvo)
    for k in range(q): alvo.append((t1 - t0) / q if n != 'riff' else d); prior.append(t0 + (t1 - t0) * k / q)
N = len(alvo); bord = set(ini.values()); W = int(1.0 * fps)
custo = np.full((N, 2 * W + 1), -1e9); volta = np.zeros((N, 2 * W + 1), int); base = [int(p * fps) - W for p in prior]
def o_(k): i = np.arange(2 * W + 1) + base[k]; return np.where((i >= 0) & (i < F), oe[np.clip(i, 0, F - 1)], -5)
custo[0] = o_(0) - 0.002 * np.abs(np.arange(2 * W + 1) - W)
for k in range(1, N):
    d = alvo[k - 1] * fps; fol = 0.3 if k in bord or k - 1 in bord else 0.12
    ob = o_(k)
    for s in range(int(d * (1 - fol)), int(d * (1 + fol)) + 2):
        pen = -(8 if fol > .2 else 60) * np.log(s / d) ** 2 * (4 if d > 100 else 2)
        j = np.arange(2 * W + 1) + base[k] - s - base[k - 1]; ok = (j >= 0) & (j < 2 * W + 1)
        meio = np.clip(np.arange(2 * W + 1) + base[k] - s // 2, 0, F - 1)
        v = np.where(ok, custo[k - 1][np.clip(j, 0, 2 * W)], -1e9) + pen + (0.4 * oe[meio] if d > 100 else 0)
        m = v > custo[k]; custo[k][m] = v[m]; volta[k][m] = j[m]
    custo[k] += ob
p = [int(np.argmax(custo[-1]))]
for k in range(N - 1, 0, -1): p.append(int(volta[k][p[-1]]))
b = np.array([(x + base[k]) / fps for k, x in zip(range(N - 1, -1, -1), p)])[::-1]
b -= 0.022                                                           # o ataque medido nos stems vem ~22 ms antes do pico da curva de ataques
# alisa dentro de cada parte (regressão quadrática local), sem misturar velocidades
lisa = b.copy()
nomes = list(ini); lim = [ini[n] for n in nomes] + [N]
for a, z in zip(lim, lim[1:]):
    rap = np.median(np.diff(b[a:z])) < 0.5; w = 6 if rap else 2
    for i in range(a, z):
        q = np.arange(max(a, i - w), min(z, i + w + 1)); lisa[i] = np.polyval(np.polyfit(q - i, b[q], 2), 0) if len(q) > 3 else b[i]
json.dump({'partes': ini, 'fim': N, 'bruta': b.round(4).tolist(), 'lisa': lisa.round(4).tolist()}, open(D / 'batidas.json', 'w'))
print('desvio bruta × lisa: mediana', round(1000 * float(np.median(abs(b - lisa)))), 'ms, p95', round(1000 * float(np.percentile(abs(b - lisa), 95))), 'ms')
for n, a, z in zip(nomes, lim, lim[1:]):
    d = np.diff(lisa[a:z]); print(f'{n:8s} bat {a:3d}–{z:3d}  {b[a]:7.2f} s  bpm {60/np.median(d):.1f} (min {60/d.max():.1f} max {60/d.min():.1f})')
