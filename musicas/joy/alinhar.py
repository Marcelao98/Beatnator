"""Alinha a partitura (notas.json) com a gravação de referência (DTW sobre croma) e extrai a INTERPRETAÇÃO dela:
  - mapa tempo da partitura (semínimas) -> segundos na gravação (rubato, fermatas, pausas, respirações)
  - curva de volume da gravação em cada tempo da partitura (dB)
Uso: python alinhar.py <referencia.mp3> <notas.json> <transposição em semitons inteiros> <saida.json>
A música continua saindo da partitura; da gravação vem só o "como tocar"."""
import os, sys, json, numpy as np, librosa
from scipy.spatial.distance import cdist
from scipy.ndimage import uniform_filter1d

ref, arq, k, saida = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
y, sr = librosa.load(ref, sr=22050, mono=True)
tun = float(librosa.estimate_tuning(y=y, sr=sr))
HOP = int(22050 * float(os.environ.get('HOP_S', 0.1)))     # quadro do áudio (s)
R = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=HOP, tuning=tun)
rms = librosa.feature.rms(y=y, hop_length=HOP)[0]; db = 20 * np.log10(rms + 1e-6); db -= db.max()
ativo = np.nonzero(db > -40)[0]; a0, a1 = ativo[0], ativo[-1]       # sem o silêncio/abertura do vídeo
Rn = R[:, a0:a1 + 1] / (np.linalg.norm(R[:, a0:a1 + 1], axis=0) + 1e-9)

d = json.load(open(arq)); du = {int(n): v for n, v in d['duracoes'].items()}
ini = {}; b = 0
for n in sorted(du): ini[n] = b; b += du[n]
TOT = b; PASSO = float(os.environ.get('PASSO', 0.25))
S = np.zeros((12, int(TOT / PASSO)))
for p in d['pautas']:
    for n, t, dd, ms, l, e in p['notas']:
        for m in ms:
            i0 = int((ini[n] + t) / PASSO); i1 = max(i0 + 1, int((ini[n] + t + dd) / PASSO))
            S[(m + k) % 12, i0:i1] += 1
vazio = S.sum(axis=0) == 0
S[:, vazio] = 1.0 / np.sqrt(12)                              # pausa: casa com qualquer coisa (barato)
Sn = S / np.linalg.norm(S, axis=0)
C = np.nan_to_num(cdist(Sn.T, Rn.T, 'cosine'), nan=1.0)
D, wp = librosa.sequence.dtw(C=C)
wp = wp[::-1]
# pra cada passo da partitura: o primeiro quadro de áudio alinhado
seg = np.full(Sn.shape[1], np.nan)
for i, j in wp:
    if np.isnan(seg[i]): seg[i] = (a0 + j) * HOP / sr
# suaviza e força monotonia (o DTW anda em degraus)
seg = uniform_filter1d(seg, 9, mode='nearest')
seg = np.maximum.accumulate(seg)
fim = (a1 + 1) * HOP / sr
batidas = np.arange(Sn.shape[1] + 1) * PASSO
segundos = np.concatenate([seg, [max(seg[-1] + 0.5, fim)]])
segundos -= segundos[0]
vol = [float(np.interp((s + a0 * HOP / sr) / (HOP / sr), np.arange(len(db)), uniform_filter1d(db, 15))) for s in segundos]
json.dump(dict(batidas=batidas.tolist(), segundos=segundos.tolist(), volume_db=vol, afinacao=tun, transposicao=k,
               custo=float(D[-1, -1] / len(wp))), open(saida, 'w'))
c = {n: float(np.interp(ini[n], batidas, segundos)) for n in sorted(ini)}
print(f'custo {D[-1, -1] / len(wp):.3f}; duração {segundos[-1]:.1f} s; afinação {tun:+.2f}')
print('início de compasso (s):', ' '.join(f'{n}:{c[n]:.0f}' for n in sorted(c) if n % 4 == 1 or n in (17, 21, 33, 39, 42, 59, 66, 68)))
bpm = 60 * np.diff([c[n] for n in sorted(c)]) ** -1 * 4
print('♩ por compasso:', ' '.join(f'{v:.0f}' for v in bpm))
