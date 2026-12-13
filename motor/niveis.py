"""Nível (dB) de cada stem a cada 16 batidas + ataque de bateria/baixo por fase do compasso.  Uso: python niveis.py <pasta> [n]"""
import json, sys, numpy as np, soundfile as sf, librosa
D = sys.argv[1] + '/dados/'; n = int(sys.argv[2]) if len(sys.argv) > 2 else 4; B = np.array(json.load(open(D + 'batidas.json'))['lisa'])
print('R     ', ' '.join(f'{r:3d}' for r in range(0, len(B) - 1, 16)))
for s in ('vocals', 'drums', 'bass', 'other'):
    x, sr = sf.read(D + s + '.wav', dtype='float32'); x = x.mean(1)
    print(f'{s:6s}', ' '.join(f'{10 * np.log10(np.mean(x[int(B[r] * sr):int(B[min(len(B) - 1, r + 16)] * sr)] ** 2) + 1e-12):3.0f}' for r in range(0, len(B) - 1, 16)))
    if s in ('drums', 'bass'):
        y = librosa.resample(x, orig_sr=sr, target_sr=22050); oe = librosa.onset.onset_strength(y=y, sr=22050, hop_length=256)
        a = np.array([oe[max(0, int(t * 22050 / 256) - 3):int(t * 22050 / 256) + 4].max() for t in B]); print('   ataque por fase:', [round(float(a[p::n].mean()), 2) for p in range(n)])
