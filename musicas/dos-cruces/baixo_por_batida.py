"""Dos Cruces, parte final (R 368+): a nota do baixo da gravação em cada batida, só entre Lá, Sol e Mi (o vamp da
banda), alisada por maioria de 3 batidas → dados/baixo.json {R: classe}.  Uso: python baixo_por_batida.py"""
import json, pathlib, numpy as np, soundfile as sf, librosa
D = pathlib.Path(__file__).parent / 'dados'; B = np.array(json.load(open(D / 'batidas.json'))['lisa'])
x, sr = sf.read(str(D / 'bass.wav'), dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
C = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=512, fmin=librosa.note_to_hz('C1'), n_octaves=4); tc = np.arange(C.shape[1]) * 512 / 22050
OP = [9, 7, 4]; bruto = [OP[int(np.argmax(C[OP][:, (tc >= B[i]) & (tc < B[i + 1])].mean(1)))] for i in range(368, len(B) - 1)]
liso = [max(set(bruto[max(0, i - 1):i + 2]), key=bruto[max(0, i - 1):i + 2].count) for i in range(len(bruto))]
json.dump({str(368 + i): v for i, v in enumerate(liso)}, open(D / 'baixo.json', 'w'))
print(''.join({9: 'A', 7: 'G', 4: 'E'}[v] for v in liso))
