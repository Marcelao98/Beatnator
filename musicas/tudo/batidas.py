"""Grade de batidas da gravação (Clube da Esquina, 1972) → dados/batidas.json.
librosa beat_track na mistura (start_bpm 96, tightness alto), depois alisada: cada batida = regressão quadrática local
(±6 batidas), pra tirar o tremido do hop (11,6 ms). A banda acelera ao vivo: ~92 bpm no começo, ~100 no fim.
Fase dos compassos (conferida pelos acordes do violão e pela melodia do Milton): batida 0 = 1º tempo do c. 1;
o verso 1 começa na batida 16 (11,1 s). Uso: python batidas.py"""
import json, pathlib
import numpy as np, soundfile as sf, librosa
AQUI = pathlib.Path(__file__).parent
x, sr = sf.read(str(AQUI / 'dados/gravacao.wav'), dtype='float32')
y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
oe = librosa.onset.onset_strength(y=y, sr=22050, hop_length=256)
_, b = librosa.beat.beat_track(onset_envelope=oe, sr=22050, hop_length=256, start_bpm=96, tightness=400, units='time')
k = np.arange(len(b)); lisa = np.empty_like(b)
for i in k:
    j = k[max(0, i - 6):i + 7]; p = np.polyfit(j - i, b[j], 2); lisa[i] = p[-1]
json.dump({'bruta': [round(float(v), 4) for v in b], 'lisa': [round(float(v), 4) for v in lisa]},
          open(AQUI / 'dados/batidas.json', 'w'))
print(len(b), 'batidas;', 'desvio bruta × lisa máx', round(float(np.abs(b - lisa).max()) * 1000), 'ms')
