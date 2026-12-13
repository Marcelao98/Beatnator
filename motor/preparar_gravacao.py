"""Prepara uma faixa do Clube da Esquina pro motor/pista.py: stems, grade de batidas, afinação, harmonia por compasso
e um relatório pra desenhar o roteiro.   Uso: python preparar_gravacao.py <pasta da faixa> <NN> [--bpm N] [--compasso N] [--fase N]
Fonte: o MP3 NN do acervo do Retronator (o disco), mais a análise (NN.json: andamento, tom) e, quando existe, a
partitura alinhada (NN.alinhado.json: cifras com tempo).  Gera em <pasta>/dados:
  gravacao.wav + vocals/bass/drums/other.wav (demucs htdemucs; fora do git)
  batidas.json   — beat_track do librosa na mistura, alisado por regressão quadrática local (±6 batidas)
  harmonia.json  — afinação (estimate_tuning no stem "other"), fase do compasso e, por compasso, a cifra que melhor
                   casa com o croma da banda + o baixo da gravação: vocabulário = as 24 tríades maiores e menores
                   (as do tom levam um empurrão) + as cifras da partitura alinhada (empurrão maior)."""
import argparse, glob, json, pathlib, subprocess, sys, tempfile
import numpy as np, soundfile as sf, librosa
ap = argparse.ArgumentParser(); ap.add_argument('pasta'); ap.add_argument('nn'); ap.add_argument('--bpm', type=float)
ap.add_argument('--compasso', type=int, default=4); ap.add_argument('--fase', type=int); ap.add_argument('--tight', type=float, default=300); ap.add_argument('--sem-partitura', action='store_true')
A = ap.parse_args(); D = pathlib.Path(A.pasta) / 'dados'; D.mkdir(parents=True, exist_ok=True)
ACERVO = pathlib.Path.home() / 'Repositórios/Retronator/acervo/1972-milton-nascimento-lo-borges-clube-da-esquina'
VENV = pathlib.Path(sys.executable).parent
if not (D / 'vocals.wav').exists():
    mp3 = glob.glob(str(ACERVO / f'{A.nn} *.mp3'))[0]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mp3, '-ar', '44100', '-ac', '2', f'{tmp}/orig.wav'], check=True)
        subprocess.run([str(VENV / 'demucs'), '-n', 'htdemucs', '-o', f'{tmp}/sep', f'{tmp}/orig.wav'], check=True, capture_output=True)
        subprocess.run(['cp', f'{tmp}/orig.wav', str(D / 'gravacao.wav')], check=True)
        for s in ('vocals', 'bass', 'drums', 'other'): subprocess.run(['cp', f'{tmp}/sep/htdemucs/orig/{s}.wav', str(D / f'{s}.wav')], check=True)
ANA = json.load(open(ACERVO / f'mega-drive/analise/{A.nn}.json')); ALI = ACERVO / f'mega-drive/analise/{A.nn}.alinhado.json'
st = {}
for s in ('gravacao', 'vocals', 'bass', 'drums', 'other'):
    x, sr = sf.read(str(D / f'{s}.wav'), dtype='float32'); st[s] = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
y = st['gravacao']; dur = len(y) / 22050; N = 'C C# D D# E F F# G G# A A# B'.split()
print(f"== {ANA['arquivo']}  {dur:.0f} s; análise: {ANA['andamento']['bpm']} bpm, {ANA['tonalidade']['tonica']} {ANA['tonalidade']['modo']}")
dbs = lambda x, a, b: 10 * np.log10(np.mean(x[int(a * 22050):int(b * 22050)] ** 2) + 1e-12)
print('   t    mix   voz baixo   bat outros')
for a in range(0, int(dur), 10): print(f'{a:4d}', *[f'{dbs(st[s], a, min(dur, a + 10)):6.1f}' for s in ('gravacao', 'vocals', 'bass', 'drums', 'other')])
v = st['vocals']; h = 220; r = np.array([np.sqrt(np.mean(v[i:i + h] ** 2)) for i in range(0, len(v) - h, h)]); r = np.convolve(r, np.ones(30) / 30, 'same')
m = 20 * np.log10(r + 1e-9) > -36; e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); seg = [(a / 100.2, b / 100.2) for a, b in zip(e[::2], e[1::2]) if b - a > 40]
j = [list(seg[0])] if seg else []
for a, b in seg[1:]:
    if a - j[-1][1] < 2.5: j[-1][1] = b
    else: j.append([a, b])
# ---- batidas
bpm0 = A.bpm or ANA['andamento']['bpm']
oe = librosa.onset.onset_strength(y=y, sr=22050, hop_length=256)
tg = librosa.feature.tempogram(onset_envelope=oe, sr=22050, hop_length=256); f = librosa.tempo_frequencies(tg.shape[0], sr=22050, hop_length=256)
k = (f > 40) & (f < 320); print('tempograma (picos):', np.round(f[k][np.argsort(tg.mean(1)[k])[::-1][:6]], 1))
_, b = librosa.beat.beat_track(onset_envelope=oe, sr=22050, hop_length=256, start_bpm=bpm0, tightness=A.tight, units='time')
kk = np.arange(len(b)); B = np.empty_like(b)
for i in kk:
    q = kk[max(0, i - 6):i + 7]; B[i] = np.polyfit(q - i, b[q], 2)[-1]
json.dump({'bruta': [round(float(x), 4) for x in b], 'lisa': [round(float(x), 4) for x in B]}, open(D / 'batidas.json', 'w'))
ib = 60 / np.diff(B); print(f'batidas: {len(B)} (start {bpm0}); 1ª em {B[0]:.2f} s; bpm por 32:', [round(float(np.median(ib[i:i + 32])), 1) for i in range(0, len(ib), 32)])
R = lambda t: int(np.argmin(np.abs(B - t)))
print('voz canta (s → batida R):', [(round(a, 1), round(b_, 1), R(a), R(b_)) for a, b_ in j])
# ---- compasso: autocorrelação do acento (grave + ataque) por batida
gr = librosa.onset.onset_strength(y=st['bass'] + st['drums'] + 0.5 * st['other'], sr=22050, hop_length=256)
ac_ = np.array([gr[max(0, int(t * 22050 / 256) - 2):int(t * 22050 / 256) + 3].max() for t in B]); ac_ = ac_ - ac_.mean()
print('acento, autocorrelação por nº de batidas:', {L: round(float(np.sum(ac_[L:] * ac_[:-L]) / np.sum(ac_ * ac_)), 2) for L in range(2, 9)})
# ---- afinação e harmonia
afin = float(librosa.estimate_tuning(y=st['other'], sr=22050)); print('afinação (other):', round(afin, 2), '| baixo:', round(float(librosa.estimate_tuning(y=st['bass'], sr=22050)), 2))
CO = librosa.feature.chroma_cqt(y=st['other'], sr=22050, hop_length=512, tuning=afin)
tem_baixo = dbs(st['bass'], 0, dur) > -45
CB = librosa.feature.chroma_cqt(y=st['bass'] if tem_baixo else st['other'], sr=22050, hop_length=512, tuning=afin, fmin=librosa.note_to_hz('C1'), n_octaves=3 if not tem_baixo else 4)
tc = np.arange(CO.shape[1]) * 512 / 22050
oc = json.load(open(ALI))['ocorrencias'] if ALI.exists() and not A.sem_partitura else []; cif = [a for o in oc for a in o['acordes']]
n = A.compasso
if A.fase is not None: fase = A.fase
elif oc:
    ini = [R(o['inicio']) for o in oc]; fase = int(np.bincount([i % n for i in ini], minlength=n).argmax())
    print('inícios dos trechos da partitura (R, mod):', [(o['trecho'], i, i % n) for o, i in zip(oc, ini)])
else:                                                                # sem partitura: a fase em que o croma mais muda na virada do compasso
    cb = np.stack([CO[:, (tc >= B[i]) & (tc < B[i + 1])].mean(1) for i in range(len(B) - 1)], 1); cb /= np.linalg.norm(cb, axis=0, keepdims=True) + 1e-9
    mud = 1 - np.sum(cb[:, 1:] * cb[:, :-1], 0); nota = [float(mud[np.arange(p - 1, len(mud), n)[np.arange(p - 1, len(mud), n) >= 0]].mean()) + 0.5 * float(ac_[p::n].mean()) / (np.abs(ac_).max() + 1e-9) for p in range(n)]
    fase = int(np.argmax(nota)); print('fase por mudança de croma + acento:', np.round(nota, 3))
ton = N.index({'Db': 'C#', 'Eb': 'D#', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#'}.get(ANA['tonalidade']['tonica'], ANA['tonalidade']['tonica'])); esc = [(ton + x) % 12 for x in ((0, 2, 3, 5, 7, 8, 10) if ANA['tonalidade']['modo'] == 'menor' else (0, 2, 4, 5, 7, 9, 11))]
VOC = {}
for rz in range(12):
    for nome, iv in (('', (0, 4, 7)), ('m', (0, 3, 7))):
        cls = [(rz + x) % 12 for x in iv]; VOC[N[rz] + nome] = (rz, cls, 0.06 if all(c in esc for c in cls) else 0.0)
for a in cif: VOC[a['nome']] = (a['raiz'], a['classes'], 0.0)
comp = []; ult = None; ok = tot = 0
for i in range(fase, len(B) - n, n):
    par = next((a for a in cif if a['inicio'] <= (B[i] + B[i + n // 2]) / 2 < a['fim']), None) or (ult if cif else None); ult = par
    k = (tc >= B[i]) & (tc < B[i + n]); vb = CB[:, k].mean(1); vb = vb / (vb.max() + 1e-9); vo = CO[:, k].mean(1); vo = vo / (np.linalg.norm(vo) + 1e-9)
    bx = int(np.argmax(vb)); nota = {}
    for nome, (rz, cls, bonus) in VOC.items():
        t = np.zeros(12); t[cls] = 1; t[rz] = 1.5
        nota[nome] = float(vo @ t / np.linalg.norm(t)) + 0.5 * max(vb[rz], 0.6 * vb[cls[2]]) + bonus + (0.2 if par and par['nome'] == nome else 0)
    nome = max(nota, key=nota.get); rz, cls, _ = VOC[nome]
    comp.append({'batida': i, 'nome': nome, 'raiz': rz, 'baixo': bx if bx in cls else rz, 'classes': list(cls), 'partitura': par and par['nome']})
    if par: tot += 1; ok += par['nome'] == nome
json.dump({'afinacao': round(afin, 2), 'fase': fase, 'compasso': n, 'compassos': comp}, open(D / 'harmonia.json', 'w'))
print(f'fase do compasso: {fase} ({n} por compasso); harmonia por compasso (R, s, cifra/baixo; * = diferente da partitura):')
for q in range(0, len(comp), 8):
    print(f'{comp[q]["batida"]:4d} {B[comp[q]["batida"]]:6.1f}', ' '.join(f'{c["nome"][:6]:6s}/{N[c["baixo"]]:2s}' + ('*' if c['partitura'] and c['partitura'] != c['nome'] else ' ') for c in comp[q:q + 8]))
if tot: print(f'cifra escolhida = cifra da partitura em {ok} de {tot} compassos')
print('seções da análise do Retronator:', [(round(s['inicio']), round(s['fim']), s['rotulo']) for s in ANA['secoes']])
