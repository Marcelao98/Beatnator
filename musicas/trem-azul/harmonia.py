"""Harmonia de O Trem Azul por compasso → dados/harmonia.json. As cifras vêm da partitura alinhada no Retronator
(analise/03.alinhado.json: lead sheet, cobre 91% da faixa); onde ela não cobre, vale o acorde anterior. A fase do
compasso (qual batida é o 1) sai dos inícios dos trechos alinhados. Confere o baixo de cada compasso contra o croma do
stem de baixo da gravação (afinação +0,30: a fita está 30 cents acima).  Uso: python harmonia.py"""
import json, pathlib
import numpy as np, soundfile as sf, librosa
AQUI = pathlib.Path(__file__).parent; D = AQUI / 'dados'; AFIN = 0.30
B = np.array(json.load(open(D / 'batidas.json'))['lisa'])
ALI = pathlib.Path.home() / 'Repositórios/Retronator/acervo/1972-milton-nascimento-lo-borges-clube-da-esquina/mega-drive/analise/03.alinhado.json'
oc = json.load(open(ALI))['ocorrencias']; ac = [a for o in oc for a in o['acordes']]
ini = [int(np.argmin(np.abs(B - o['inicio']))) for o in oc]
print('inícios dos trechos (batida, mod 4, erro ms):', [(o['trecho'], i, i % 4, int(1000 * (B[i] - o['inicio']))) for o, i in zip(oc, ini)])
FASE = int(np.bincount([i % 4 for i in ini], minlength=4).argmax()); print('fase do compasso:', FASE)
x, sr = sf.read(str(D / 'bass.wav'), dtype='float32'); y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=22050)
C = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=512, tuning=AFIN, fmin=librosa.note_to_hz('C1'), n_octaves=4); tc = np.arange(C.shape[1]) * 512 / 22050
# o vocabulário da música (cifras da partitura): em cada compasso vale a cifra que melhor casa com o croma da banda
# (stem "other") + o baixo da gravação, com um empurrão pra cifra que a partitura alinhada indica
VOC = {'C7+': (0, [0, 4, 7, 11]), 'F7+': (5, [5, 9, 0, 4]), 'Ab7+': (8, [8, 0, 3, 7]), 'Eb7+': (3, [3, 7, 10, 2]), 'Bb7+': (10, [10, 2, 5, 9]),
       'Db7+': (1, [1, 5, 8, 0]), 'D7': (2, [2, 6, 9, 0]), 'Gsus': (7, [7, 0, 2]), 'G7b9add13': (7, [7, 11, 5, 8, 4])}
xo, sr = sf.read(str(D / 'other.wav'), dtype='float32'); yo = librosa.resample(xo.mean(1), orig_sr=sr, target_sr=22050)
CO = librosa.feature.chroma_cqt(y=yo, sr=22050, hop_length=512, tuning=AFIN)
N = 'C C# D D# E F F# G G# A A# B'.split(); comp = []; ult = None; ok = tot = 0
for i in range(FASE, len(B) - 4, 4):
    par = next((a for a in ac if a['inicio'] <= (B[i] + B[i + 2]) / 2 < a['fim']), None) or ult; ult = par
    k = (tc >= B[i]) & (tc < B[i + 4]); vb = C[:, k].mean(1); vb = vb / (vb.max() + 1e-9); vo = CO[:, k].mean(1); vo = vo / (np.linalg.norm(vo) + 1e-9)
    bx = int(np.argmax(vb)); nota = {}
    for nome, (raiz, cls) in VOC.items():
        t = np.zeros(12); t[cls] = 1; t[raiz] = 1.5
        nota[nome] = float(vo @ t / np.linalg.norm(t)) + 0.5 * max(vb[raiz], 0.6 * vb[cls[2]]) + (0.2 if par and par['nome'] == nome else 0)
    nome = max(nota, key=nota.get); raiz, cls = VOC[nome]
    comp.append({'batida': i, 'nome': nome, 'raiz': raiz, 'baixo': bx if bx in cls else raiz, 'classes': cls, 'partitura': par and par['nome'], 'baixo_gravacao': bx})
    tot += 1; ok += bool(par and par['nome'] == nome)
json.dump({'afinacao': AFIN, 'fase': FASE, 'compassos': comp}, open(D / 'harmonia.json', 'w'))
for j in range(0, len(comp), 8):
    print(f'{comp[j]["batida"]:3d} {B[comp[j]["batida"]]:6.1f}', ' '.join(f'{c["nome"][:5]:5s}/{N[c["baixo"]]:2s}' + ('*' if c['partitura'] != c['nome'] else ' ') for c in comp[j:j + 8]))
print('cifra escolhida = cifra da partitura em', ok, 'de', tot, 'compassos (* = diferente)')
