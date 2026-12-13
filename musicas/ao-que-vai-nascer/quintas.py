"""Ao Que Vai Nascer: em quais compassos a fundamental do harmonia.json é confiável → dados/quintas.json {R: classe}.
Confiável = a quinta aberta (fundamental + quinta) é a mais forte do croma da banda e leva ≥ 30% dele, ou o baixo da
gravação (quando existe, R 161–209) toca essa nota. Nos outros compassos a pista se cala.  Uso: python quintas.py"""
import json, pathlib, numpy as np, soundfile as sf, librosa
D = pathlib.Path(__file__).parent / 'dados'; B = np.array(json.load(open(D / 'batidas.json'))['lisa']); H = json.load(open(D / 'harmonia.json'))
le = lambda s: librosa.resample(sf.read(str(D / f'{s}.wav'), dtype='float32')[0].mean(1), orig_sr=44100, target_sr=22050)
o, b = le('other'), le('bass'); tc = lambda C: np.arange(C.shape[1]) * 512 / 22050
C = librosa.feature.chroma_cqt(y=o + b, sr=22050, hop_length=512, tuning=H['afinacao']); T = tc(C)
CB = librosa.feature.chroma_cqt(y=b, sr=22050, hop_length=512, tuning=H['afinacao'], fmin=librosa.note_to_hz('C1'), n_octaves=4)
Q = {}
for c in H['compassos']:
    i = c['batida']; z = min(i + 4, len(B) - 1)
    if i >= 277: break
    k = (T >= B[i]) & (T < B[z]); v = C[:, k].mean(1); v /= v.sum(); rz = c['raiz']
    melhor = max(range(12), key=lambda p: v[p] + v[(p + 7) % 12])
    tem_baixo = 10 * np.log10(np.mean(b[int(B[i] * 22050):int(B[z] * 22050)] ** 2) + 1e-12) > -45
    if (melhor == rz and v[rz] + v[(rz + 7) % 12] >= 0.30) or (tem_baixo and int(np.argmax(CB[:, k].mean(1))) == rz): Q[i] = rz
json.dump(Q, open(D / 'quintas.json', 'w')); N = 'C C# D D# E F F# G G# A A# B'.split()
print(len(Q), 'de', sum(c['batida'] < 277 for c in H['compassos']), 'compassos:', ' '.join(f'{i}:{N[p]}' for i, p in Q.items()))
