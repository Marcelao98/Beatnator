"""Mede a gravação (dados/gravacao.wav + stems do preparar.sh) pra desenhar o roteiro: energia por stem, onde a voz
canta, andamento, se o compasso é de 3 ou de 4, afinação, tom e a harmonia por compasso. Grava dados/batidas.json
(beat_track alisado) e dados/harmonia.json.   Uso: python medir.py [--bpm N] [--compasso N] [--fase N] [--tight N]
(o mesmo método do motor/preparar_gravacao.py, sem depender do acervo do Clube da Esquina)"""
import argparse, json, pathlib
import numpy as np, soundfile as sf, librosa
ap = argparse.ArgumentParser(); ap.add_argument('--bpm', type=float); ap.add_argument('--compasso', type=int)
ap.add_argument('--fase', type=int); ap.add_argument('--tight', type=float, default=300)
A = ap.parse_args(); D = pathlib.Path(__file__).parent / 'dados'; SR = 22050; N = 'C C# D D# E F F# G G# A A# B'.split()
st = {}
for s in ('gravacao', 'vocals', 'bass', 'drums', 'other'):
    x, sr = sf.read(str(D / f'{s}.wav'), dtype='float32'); st[s] = librosa.resample(x.mean(1), orig_sr=sr, target_sr=SR)
y = st['gravacao']; dur = len(y) / SR
dbs = lambda x, a, b: 10 * np.log10(np.mean(x[int(a * SR):int(b * SR)] ** 2) + 1e-12)
print(f'== {dur:.0f} s\n   t    mix   voz baixo   bat outros')
for a in range(0, int(dur), 10): print(f'{a:4d}', *[f'{dbs(st[s], a, min(dur, a + 10)):6.1f}' for s in ('gravacao', 'vocals', 'bass', 'drums', 'other')])
# ---- onde a voz canta
v = st['vocals']; h = 220; r = np.array([np.sqrt(np.mean(v[i:i + h] ** 2)) for i in range(0, len(v) - h, h)]); r = np.convolve(r, np.ones(30) / 30, 'same')
m = 20 * np.log10(r + 1e-9) > -36; e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); seg = [(a / 100.2, b / 100.2) for a, b in zip(e[::2], e[1::2]) if b - a > 40]
j = [list(seg[0])] if seg else []
for a, b in seg[1:]:
    if a - j[-1][1] < 2.5: j[-1][1] = b
    else: j.append([a, b])
# ---- andamento e batidas (a base rítmica aqui é o violão: stem "other" + o que houver de baixo e bateria)
base = st['other'] + st['bass'] + st['drums']
oe = librosa.onset.onset_strength(y=base, sr=SR, hop_length=256)
tg = librosa.feature.tempogram(onset_envelope=oe, sr=SR, hop_length=256); f = librosa.tempo_frequencies(tg.shape[0], sr=SR, hop_length=256)
k = (f > 40) & (f < 320); print('tempograma (picos, bpm):', np.round(f[k][np.argsort(tg.mean(1)[k])[::-1][:8]], 1))
bpm0 = A.bpm or float(librosa.feature.tempo(onset_envelope=oe, sr=SR, hop_length=256)[0])
_, b = librosa.beat.beat_track(onset_envelope=oe, sr=SR, hop_length=256, start_bpm=bpm0, tightness=A.tight, units='time')
kk = np.arange(len(b)); B = np.empty_like(b)
for i in kk:
    q = kk[max(0, i - 6):i + 7]; B[i] = np.polyfit(q - i, b[q], 2)[-1]
json.dump({'bruta': [round(float(x), 4) for x in b], 'lisa': [round(float(x), 4) for x in B]}, open(D / 'batidas.json', 'w'))
ib = 60 / np.diff(B); print(f'batidas: {len(B)} (partida {bpm0:.1f}); 1ª em {B[0]:.2f} s; bpm por 32:', [round(float(np.median(ib[i:i + 32])), 1) for i in range(0, len(ib), 32)])
R = lambda t: int(np.argmin(np.abs(B - t)))
print('voz canta (s → batida R):', [(round(a, 1), round(b_, 1), R(a), R(b_)) for a, b_ in j])
# ---- compasso: de quantas em quantas batidas o acento se repete
ac_ = np.array([oe[max(0, int(t * SR / 256) - 2):int(t * SR / 256) + 3].max() for t in B]); ac_ = ac_ - ac_.mean()
auto = {L: round(float(np.sum(ac_[L:] * ac_[:-L]) / np.sum(ac_ * ac_)), 2) for L in range(2, 9)}
print('acento, autocorrelação por nº de batidas:', auto)
n = A.compasso or (3 if auto[3] + auto[6] > auto[4] + auto[8] else 4)
# ---- afinação, tom e harmonia por compasso
afin = float(librosa.estimate_tuning(y=st['other'], sr=SR)); print('afinação (other):', round(afin, 2), 'semitom')
CO = librosa.feature.chroma_cqt(y=st['other'], sr=SR, hop_length=512, tuning=afin); tc = np.arange(CO.shape[1]) * 512 / SR
CB = librosa.feature.chroma_cqt(y=st['other'] + st['bass'], sr=SR, hop_length=512, tuning=afin, fmin=librosa.note_to_hz('C1'), n_octaves=3)
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
cm = CO.mean(1) + librosa.feature.chroma_cqt(y=st['vocals'], sr=SR, hop_length=512, tuning=afin).mean(1)
tons = sorted(((float(np.corrcoef(cm, np.roll(p, t))[0, 1]), N[t] + s) for t in range(12) for p, s in ((MAJ, ' maior'), (MIN, ' menor'))), reverse=True)
print('tom (Krumhansl, croma de voz + violão):', [(nm, round(c, 2)) for c, nm in tons[:4]])
ton = N.index(tons[0][1].split()[0]); esc = [(ton + x) % 12 for x in ((0, 2, 3, 5, 7, 8, 10) if 'menor' in tons[0][1] else (0, 2, 4, 5, 7, 9, 11))]
if A.fase is not None: fase = A.fase
else:
    cb = np.stack([CO[:, (tc >= B[i]) & (tc < B[i + 1])].mean(1) for i in range(len(B) - 1)], 1); cb /= np.linalg.norm(cb, axis=0, keepdims=True) + 1e-9
    mud = 1 - np.sum(cb[:, 1:] * cb[:, :-1], 0)
    nota = [float(mud[[q for q in range(p - 1, len(mud), n) if q >= 0]].mean()) + 0.5 * float(ac_[p::n].mean()) / (np.abs(ac_).max() + 1e-9) for p in range(n)]
    fase = int(np.argmax(nota)); print('fase por mudança de croma + acento:', np.round(nota, 3))
VOC = {}
for rz in range(12):
    for nome, iv in (('', (0, 4, 7)), ('m', (0, 3, 7))):
        cls = [(rz + x) % 12 for x in iv]; VOC[N[rz] + nome] = (rz, cls, 0.06 if all(c in esc for c in cls) else 0.0)
comp = []
for i in range(fase, len(B) - n, n):
    kq = (tc >= B[i]) & (tc < B[i + n]); vb = CB[:, kq].mean(1); vb = vb / (vb.max() + 1e-9); vo = CO[:, kq].mean(1); vo = vo / (np.linalg.norm(vo) + 1e-9)
    bx = int(np.argmax(vb)); nota = {}
    for nome, (rz, cls, bonus) in VOC.items():
        t = np.zeros(12); t[cls] = 1; t[rz] = 1.5
        nota[nome] = float(vo @ t / np.linalg.norm(t)) + 0.5 * max(vb[rz], 0.6 * vb[cls[2]]) + bonus
    nome = max(nota, key=nota.get); rz, cls, _ = VOC[nome]
    comp.append({'batida': i, 'nome': nome, 'raiz': rz, 'baixo': bx if bx in cls else rz, 'classes': list(cls)})
json.dump({'afinacao': round(afin, 2), 'fase': fase, 'compasso': n, 'compassos': comp}, open(D / 'harmonia.json', 'w'))
print(f'compasso de {n}, fase {fase}; harmonia por compasso (R, s, cifra):')
for q in range(0, len(comp), 8): print(f'{comp[q]["batida"]:4d} {B[comp[q]["batida"]]:6.1f}', ' '.join(f'{c["nome"]:4s}' for c in comp[q:q + 8]))
from collections import Counter
print('acordes mais frequentes:', Counter(c['nome'] for c in comp).most_common(6))
# ---- os dois acordes, por meio compasso (a música é só i e VII: o vocabulário é restrito aos dois mais frequentes)
(c1, _), (c2, _) = Counter(c['nome'].replace('D#m', 'D#') for c in comp).most_common(2)
T = {}
for nome in (c1, c2):
    rz, cls, _ = VOC[nome]; t = np.zeros(12); t[cls] = 1; t[rz] = 1.5; T[nome] = (t / np.linalg.norm(t), rz)
meios = []
for i in range(fase, len(B) - n, n):
    for h in (0, 1):
        a = B[i] + (B[i + n] - B[i]) * h / 2; z = a + (B[i + n] - B[i]) / 2; kq = (tc >= a) & (tc < z)
        vo = CO[:, kq].mean(1); vo = vo / (np.linalg.norm(vo) + 1e-9); vb = CB[:, kq].mean(1); vb = vb / (vb.max() + 1e-9)
        s = {nome: float(vo @ t) + 0.4 * float(vb[rz]) for nome, (t, rz) in T.items()}; meios.append((max(s, key=s.get), round(abs(s[c1] - s[c2]), 2)))
print(f'os dois acordes ({c1} = 1, {c2} = 2), por meio compasso, 8 compassos por linha:')
for q in range(0, len(meios), 16): print(f'{fase + 3 * q // 2:4d}', ' '.join(''.join('1' if m == c1 else '2' for m, _ in meios[q + 2 * j:q + 2 * j + 2]) for j in range(8)))
H = json.load(open(D / 'harmonia.json')); H['dois'] = {'acordes': {c1: VOC[c1][1], c2: VOC[c2][1]}, 'meios': [m for m, _ in meios]}
json.dump(H, open(D / 'harmonia.json', 'w'))
# ---- a melodia da voz (pyin), em notas: (início s, duração s, midi já descontada a afinação)
v11 = librosa.resample(st['vocals'], orig_sr=SR, target_sr=11025)
f0, _, _ = librosa.pyin(v11, fmin=80, fmax=500, sr=11025, frame_length=1024, hop_length=128); tf = np.arange(len(f0)) * 128 / 11025
mi = np.round(librosa.hz_to_midi(f0) - afin); notas = []; i = 0
while i < len(mi):
    if np.isnan(mi[i]): i += 1; continue
    j2 = i
    while j2 + 1 < len(mi) and mi[j2 + 1] == mi[i]: j2 += 1
    if tf[j2] - tf[i] >= 0.09: notas.append((round(float(tf[i]), 3), round(float(tf[j2] - tf[i] + 128 / 11025), 3), int(mi[i])))
    i = j2 + 1
json.dump(notas, open(D / 'melodia.json', 'w'))
print(f'melodia: {len(notas)} notas; alturas mais cantadas:', Counter(N[m % 12] + str(m // 12 - 1) for _, _, m in notas).most_common(8))
