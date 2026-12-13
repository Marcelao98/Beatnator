"""Mapa da gravação: energia e velocidade local a cada 5 s, para achar as seções.  Uso: python medir.py"""
import pathlib, numpy as np, librosa
D = pathlib.Path(__file__).parent / 'dados'
y, sr = librosa.load(str(D / 'gravacao.wav'), sr=22050, mono=True)
H = 256; oe = librosa.onset.onset_strength(y=y, sr=sr, hop_length=H)
tg = librosa.feature.tempogram(onset_envelope=oe, sr=sr, hop_length=H, win_length=688)
f = librosa.tempo_frequencies(tg.shape[0], sr=sr, hop_length=H); k = (f > 50) & (f < 240)
cen = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=H)[0]
print(f'{len(y)/sr:.1f} s; afinação {librosa.estimate_tuning(y=y, sr=sr):+.2f}')
N = 'C C# D D# E F F# G G# A A# B'.split(); C = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=1024)
for t in range(0, int(len(y) / sr), 5):
    a, b = int(t * sr / H), int((t + 5) * sr / H); m = tg[:, a:b].mean(1)[k]; fk = f[k]
    pk = [i for i in range(1, len(m) - 1) if m[i] > m[i-1] and m[i] >= m[i+1]]; pk = sorted(pk, key=lambda i: -m[i])[:4]
    c = C[:, int(t * sr / 1024):int((t + 5) * sr / 1024)].mean(1)
    db = 10 * np.log10(np.mean(y[t * sr:(t + 5) * sr] ** 2) + 1e-12)
    print(f'{t//60}:{t%60:02d} {db:6.1f} dB  brilho {cen[a:b].mean():5.0f}  bpm', ' '.join(f'{fk[i]:5.0f}' for i in pk), '  notas', ' '.join(N[i] for i in np.argsort(-c)[:4]))
