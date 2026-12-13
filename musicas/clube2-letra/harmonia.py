"""Harmonia da gravação do Flávio Venturini, de 4 em 4 batidas (meio compasso), → dados/harmonia.json.
Croma CQT do stem "other" (orquestra, violões) + baixo, com a afinação da gravação (0: o Flávio está em 440; a do Milton,
a fita de 1972, está ~25 cents acima), restrita a Dó maior (o Flávio canta um tom abaixo do Milton) (o disco não sai do diatônico). Por bloco: o baixo (o pico do
croma do stem de baixo; sem baixo, a nota mais forte) e as 4 classes mais fortes. Os pads tocam isso: seguem o que
a orquestra toca de verdade, sem depender da cifra. Uso: python harmonia.py"""
import json, pathlib
import numpy as np, soundfile as sf, librosa
AQUI = pathlib.Path(__file__).parent; D = AQUI / 'dados'
AFIN = 0.0
B = np.array(json.load(open(D / 'batidas.json'))['lisa'])
DIAT = [0, 2, 4, 5, 7, 9, 11]
def croma(arq):
    x, sr = sf.read(str(D / arq), dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
    c = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=512, tuning=AFIN)
    return c, np.arange(c.shape[1]) * 512 / 22050, float(np.mean(y ** 2))
CO, tc, _ = croma('other.wav'); CB, _, _ = croma('bass.wav')
xb, sr = sf.read(str(D / 'bass.wav'), dtype='float32'); xb = xb.mean(1)
mask = np.zeros(12); mask[DIAT] = 1
blocos = []
for i in range(0, len(B) - 4, 4):
    k = (tc >= B[i]) & (tc < B[i + 4])
    v = CO[:, k].mean(1) * mask; vb = CB[:, k].mean(1) * mask
    eb = 10 * np.log10(np.mean(xb[int(B[i] * sr):int(B[i + 4] * sr)] ** 2) + 1e-10)
    baixo = int(np.argmax(vb)) if eb > -45 else int(np.argmax(v))
    pcs = [int(p) for p in np.argsort(v)[::-1][:4]]
    blocos.append({'batida': i, 'baixo': baixo, 'classes': pcs, 'baixo_db': round(float(eb), 1)})
json.dump({'afinacao': AFIN, 'blocos': blocos}, open(D / 'harmonia.json', 'w'))
N = 'C C# D D# E F F# G G# A A# B'.split()
for j in range(0, len(blocos), 4):
    print(f'{blocos[j]["batida"]:3d} {B[blocos[j]["batida"]]:6.1f}', '  '.join(
        f'{N[b["baixo"]]:>2}:' + ''.join(f'{N[p]:<3}' for p in b['classes']) for b in blocos[j:j + 4]))
