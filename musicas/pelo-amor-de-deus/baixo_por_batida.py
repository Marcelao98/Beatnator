"""Pelo Amor de Deus: a nota do baixo da gravação em cada batida (a partir de R 34, onde o baixo entra), alisada por
maioria de 3 batidas → dados/baixo.json {R: classe}.  Uso: python baixo_por_batida.py"""
import json, pathlib, numpy as np, soundfile as sf, librosa
D = pathlib.Path(__file__).parent / 'dados'; B = np.array(json.load(open(D / 'batidas.json'))['lisa'])
x, sr = sf.read(str(D / 'bass.wav'), dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
C = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=512, fmin=librosa.note_to_hz('C1'), n_octaves=4); tc = np.arange(C.shape[1]) * 512 / 22050
bruto = [int(np.argmax(C[:, (tc >= B[i]) & (tc < B[i + 1])].mean(1))) for i in range(34, len(B) - 1)]
liso = [max(set(bruto[max(0, i - 1):i + 2]), key=bruto[max(0, i - 1):i + 2].count) for i in range(len(bruto))]
json.dump({str(34 + i): v for i, v in enumerate(liso)}, open(D / 'baixo.json', 'w'))
print(''.join('C d D e E F g G a A b B'.split()[v] for v in liso))
