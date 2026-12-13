"""Stems: nível por 5 s, trechos em que a voz canta, e começo real da música.  Uso: python medir_voz.py"""
import pathlib, numpy as np, librosa
D = pathlib.Path(__file__).parent / 'dados'; SR = 22050
S = {s: librosa.load(str(D / f'{s}.wav'), sr=SR, mono=True)[0] for s in ('vocals', 'bass', 'drums', 'other')}
db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12); n = len(S['vocals'])
print('  t     voz  baixo  bater  outros')
for t in range(0, n // SR, 5): print(f'{t//60}:{t%60:02d}', *[f'{db(x[t*SR:(t+5)*SR]):6.1f}' for x in S.values()])
h = 220; v = S['vocals']; r = np.sqrt(np.convolve(v ** 2, np.ones(2205) / 2205, 'same')[::h]); m = 20 * np.log10(r + 1e-9)
for lim in (-38,):
    on = m > lim; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); j = []
    for a, b in zip(e[::2] * h / SR, e[1::2] * h / SR):
        if b - a < 0.15: continue
        if j and a - j[-1][1] < 1.2: j[-1][1] = b
        else: j.append([a, b])
    print(f'voz acima de {lim} dB:'); print('\n'.join(f'  {int(a)//60}:{a%60:05.2f} – {int(b)//60}:{b%60:05.2f}  ({b-a:4.1f} s)  {db(v[int(a*SR):int(b*SR)]):6.1f} dB' for a, b in j))
x = sum(S.values()); print('0–16 s por 0,5 s (mistura | outros):')
for i in range(32): a, b = int(i * .5 * SR), int((i + 1) * .5 * SR); print(f'{i*.5:5.1f} {db(x[a:b]):6.1f} | {db(S["other"][a:b]):6.1f}', end='\n' if i % 4 == 3 else '   ')
o = librosa.onset.onset_detect(y=S['other'][:20 * SR], sr=SR, units='time', backtrack=True); print('ataques guitarra até 20 s:', np.round(o, 2))
f0, vf, _ = librosa.pyin(S['other'][5 * SR:14 * SR], fmin=70, fmax=400, sr=SR, hop_length=512)
ant = None
for i, q in enumerate(f0):
    nt = librosa.hz_to_note(q) if vf[i] and not np.isnan(q) else None
    if nt != ant: print(f'{5 + i*512/SR:.2f}:{nt}', end=' '); ant = nt
print()
