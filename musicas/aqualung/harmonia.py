"""Confere a grade: acorde mais provável (24 tríades) a cada meio compasso, contra a partitura.  Uso: python harmonia.py"""
import json, pathlib, numpy as np, librosa
D = pathlib.Path(__file__).parent / 'dados'; SR = 22050; J = json.load(open(D / 'batidas.json')); B = np.array(J['lisa'] + [J['lisa'][-1] + 1])
N = 'C Db D Eb E F Gb G Ab A Bb B'.split(); P = J['partes']; nomes = list(P); lim = [P[n] for n in nomes] + [J['fim']]
o = librosa.load(str(D / 'other.wav'), sr=SR)[0]; bx = librosa.load(str(D / 'bass.wav'), sr=SR)[0]
CO = librosa.feature.chroma_cqt(y=o, sr=SR, hop_length=512, norm=None); CB = librosa.feature.chroma_cqt(y=bx, sr=SR, hop_length=512, norm=None, fmin=librosa.note_to_hz('C1'), n_octaves=4)
T = {}
for r in range(12):
    for s, t in (('', 4), ('m', 3)): v = np.full(12, -0.35); v[[r, (r + t) % 12, (r + 7) % 12]] = [1.1, .8, 1]; T[N[r] + s] = (v, r)
def ac(a, z):
    i, j = int(a * SR / 512), int(z * SR / 512); c = CO[:, i:j].mean(1); d = CB[:, i:j].mean(1); c = c / (c.max() + 1e-9); sb = d.max(); d = d / (sb + 1e-9) if sb > 0.02 else d * 0
    return max(T, key=lambda k: T[k][0] @ c + 0.9 * d[T[k][1]])
for n, a, z in zip(nomes, lim, lim[1:]):
    passo = 1 if n in ('riff', 'chorus1', 'chorus2', 'coda', 'riff2') else 2 if n in ('verso1', 'verso3') else 4
    larg = 14 if 'chorus' in n else 16 if passo < 4 else 32; print(f'--- {n}')
    for k in range(a, z, larg): print(f'{B[k]:7.2f}', ' '.join(f'{ac(B[q], B[min(z, q + passo)]):3s}' for q in range(k, min(z, k + larg), passo)))
