"""A batida da gravação se divide em 2 ou em 3? Mede a força dos ataques em cada fração da batida.
Uso: python subdivisao.py <pasta da faixa>"""
import json, sys, numpy as np, soundfile as sf, librosa
D = sys.argv[1] + '/dados/'; B = np.array(json.load(open(D + 'batidas.json'))['lisa'])
x, sr = sf.read(D + 'gravacao.wav', dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
oe = librosa.onset.onset_strength(y=y, sr=22050, hop_length=128); to = np.arange(len(oe)) * 128 / 22050
g = np.zeros(24); n = 0
for a, b in zip(B[:-1], B[1:]):
    g += np.interp(a + (b - a) * np.arange(24) / 24, to, oe); n += 1
g /= n; print('ataque por 1/24 da batida:', np.round(g / g.max(), 2))
print(f'meio (1/2): {g[12] / g.max():.2f} | terços (1/3, 2/3): {g[8] / g.max():.2f} {g[16] / g.max():.2f} | quartos (1/4, 3/4): {g[6] / g.max():.2f} {g[18] / g.max():.2f}')
