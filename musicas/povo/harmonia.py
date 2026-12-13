"""A nota do baixo em cada batida da gravação → dados/harmonia.json ({'baixo': [classe de altura por batida]}).
Do acompanhamento sem a voz (dados/banda.wav), faixa 40–260 Hz: a classe de altura mais forte do CQT em cada batida,
alisada (uma batida isolada diferente das duas vizinhas iguais vira a vizinha). Uso: python harmonia.py"""
import json, pathlib
import numpy as np, soundfile as sf, librosa
AQUI = pathlib.Path(__file__).parent
BAT = np.array(json.load(open(AQUI / 'dados/batidas.json'))['lisa'])
x, sr = sf.read(str(AQUI / 'dados/banda.wav'), dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=11025)
C = np.abs(librosa.cqt(y, sr=11025, hop_length=256, fmin=librosa.note_to_hz('E1'), n_bins=33, bins_per_octave=12))   # E1..C4
fps = 11025 / 256; peso = np.linspace(1.0, 0.35, 33)[:, None]; C = C * peso
pcs = []; conf = []
for i in range(len(BAT)):
    a = BAT[i]; z = BAT[i + 1] if i + 1 < len(BAT) else a + (BAT[-1] - BAT[-2])
    v = C[:, int(a * fps):max(int(z * fps), int(a * fps) + 1)].mean(1); pc = np.zeros(12)
    for b in range(33): pc[(4 + b) % 12] += v[b]
    o = np.argsort(pc)[::-1]; pcs.append(int(o[0])); conf.append(float(pc[o[0]] / (pc[o[1]] + 1e-9)))
for i in range(1, len(pcs) - 1):
    if pcs[i - 1] == pcs[i + 1] != pcs[i] and conf[i] < 1.5: pcs[i] = pcs[i - 1]
json.dump({'baixo': pcs, 'conf': [round(c, 2) for c in conf]}, open(AQUI / 'dados/harmonia.json', 'w'))
N = 'C C# D D# E F F# G G# A A# B'.split()
for i in range(0, len(pcs), 16): print(f'{i:3d}', ' '.join(f'{N[p]:2s}' for p in pcs[i:i + 16]), ' conf', round(float(np.mean(conf[i:i + 16])), 2))

# --- o acorde de cada par de batidas (pra camada de trance poder usar a terça): a tríade que melhor explica o croma da
#     gravação inteira, entre as que têm a nota do baixo como fundamental, terça ou quinta → 'acorde': [fund., terça (3|4)] ou None
g, sr2 = sf.read(str(AQUI / 'dados/gravacao.wav'), dtype='float32'); g = librosa.resample(g.mean(1), orig_sr=sr2, target_sr=11025)
CR = librosa.feature.chroma_cqt(y=g, sr=11025, hop_length=256); ac = []; nok = 0
for k in range(0, len(BAT), 2):
    a = BAT[k]; z = BAT[k + 2] if k + 2 < len(BAT) else a + 2 * (BAT[-1] - BAT[-2])
    c = CR[:, int(a * fps):max(int(z * fps), int(a * fps) + 2)].mean(1); c = c / (c.sum() + 1e-9); b = pcs[k]
    seguro = (conf[k] + conf[min(k + 1, len(conf) - 1)]) / 2 >= 1.3 and pcs[min(k + 1, len(pcs) - 1)] == b
    cands = [((b - d) % 12, t) for d, ts in ((0, (3, 4)), (4, (4,)), (3, (3,)), (7, (3, 4))) for t in ts] if seguro else [(r, t) for r in range(12) for t in (3, 4)]
    pts = sorted(((c[r] * 1.15 + c[(r + t) % 12] + c[(r + 7) % 12] + (0.04 if r == b and seguro else 0), r, t) for r, t in cands), reverse=True)
    ok = pts[0][0] >= 0.30 and pts[0][0] - pts[1][0] >= 0.004
    r0 = pts[0][1]; M, m_ = c[(r0 + 4) % 12], c[(r0 + 3) % 12]      # a terça só entra se for clara (senão fica acorde sem terça: 0)
    t0 = 4 if M >= 1.6 * m_ else 3 if m_ >= 1.6 * M else 0
    ac.append([int(r0), t0] if ok else None); nok += ok
d = json.load(open(AQUI / 'dados/harmonia.json')); d['acorde'] = ac; json.dump(d, open(AQUI / 'dados/harmonia.json', 'w'))
print(f'acordes seguros: {nok}/{len(ac)}')
for i in range(0, len(ac), 16): print(f'{2 * i:3d}', ' '.join('--  ' if x is None else f'{N[x[0]] + {3: "m", 4: "", 0: "5"}[x[1]]:4s}' for x in ac[i:i + 16]))
