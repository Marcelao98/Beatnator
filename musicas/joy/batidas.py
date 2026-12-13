"""Grade de batidas da gravação, pra a batida eletrônica seguir o maestro e cair junto com a voz original.
Só os trechos com batida (e sem mudança brusca de andamento); batidas POR COMPASSO (4 no 4/4; 2 no 6/8, 6/4 e 2/2),
dividindo cada compasso igualmente — assim compasso mal somado na leitura não desloca nada.
1. Grade por janelas (32 batidas, passo 16): período ±8 % do mapa fino, variação de andamento e fase escolhidos pelo
   que põe mais ataques (orquestra separada + voz separada) embaixo das batidas.
2. Âncoras: as manuais (dados/ancoras.json) + todas as entradas de voz depois de ≥ 1,5 batida de silêncio vocal,
   medidas na voz separada (subida de energia) perto de onde a grade prevê. Âncora que daria andamento absurdo sai.
3. Entre duas âncoras: as pontas são exatas e o nº de batidas é o da partitura; só a curva de andamento no meio é
   escolhida pelos ataques. Antes da 1ª / depois da última âncora: a grade da janela, deslocada pra passar nela.
Uso: python batidas.py <orquestra.wav> <voz.wav> <notas.json> <fino.json> <saida.json>"""
import json, pathlib, sys
import numpy as np, librosa

orq, voz, arq, fino, saida = sys.argv[1:6]
F = json.load(open(fino)); d = json.load(open(arq)); du = {int(k): v for k, v in d['duracoes'].items()}
ini = {int(k): v for k, v in F['ini_batida'].items()}
ULT = max(du); FIM_B = ini[ULT] + du[ULT]
xb = [ini[n] for n in F['compassos']] + [FIM_B]; xt = F['inicio'] + [F['fim']]
def fino_t(bb): return float(np.interp(bb, xb, xt))
SR, HOP = 22050, 128; FPS = SR / HOP
def carrega(arqv):
    y, _ = librosa.load(arqv, sr=SR, mono=True)
    o = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, lag=2)
    return y, o / (np.percentile(o, 99) + 1e-9)
_, a1 = carrega(orq); yv, a2 = carrega(voz)
n = min(len(a1), len(a2)); ON = a1[:n] + 0.7 * a2[:n]
ON = np.maximum.reduce([np.roll(ON, k) for k in (-2, -1, 0, 1, 2)])        # tolera ±23 ms
H = int(SR * 0.01); EV = 20 * np.log10(np.sqrt(np.convolve(yv ** 2, np.ones(H) / H, 'same')[::H]) + 1e-7)   # energia da voz, 10 ms
def sinal(ts): return ON[np.clip((np.asarray(ts) * FPS).astype(int), 0, len(ON) - 1)]

VOZES = {'Brt. Solo', 'B. (Solo)', 'T. (Solo)', 'S. (Solo)', 'A. (Solo)', 'sS', 'sA', 'sT', 'sB', 'S', 'A', 'T', 'B', 'A2', 'B2',
         '1. Tenore', '2. Tenore', '1.T.', '2.T.'}
peso_at = {}; voz_notas = []
for p in d['pautas']:
    for nn, t, dd, ms, l, e in p['notas']:
        k = round(ini[nn] + t, 3); peso_at[k] = peso_at.get(k, 0) + len(ms)
        if p['nome'] in VOZES: voz_notas.append((ini[nn] + t, ini[nn] + t + dd))
voz_notas.sort()
entradas = []; fim_ate = -99.0
for a, z in voz_notas:
    if a - fim_ate >= 1.5 and (not entradas or a - entradas[-1] > 0.01): entradas.append(a)
    fim_ate = max(fim_ate, z)
INSTRUMENTAL = {93, 441}
ANC_517 = json.load(open(pathlib.Path(fino).parent / 'ancoras.json'))['517']
ANC_MAN = {ini[int(k)]: v for k, v in json.load(open(pathlib.Path(fino).parent / 'ancoras.json')).items()
           if int(k) != 517}       # o c. 517 foi estimado (não medido na voz): serve pro mapa fino, não pra grade

# (1º c., último c., batidas por compasso)
SEC = [(93, 208, 4), (238, 330, 4), (332, 440, 2), (441, 516, 2), (544, 594, 2), (658, 760, 2), (766, 812, 2), (817, 835, 2),
       (853, 914, 2), (919, 939, 2)]

def grade_janelas(alvo, pt, w):
    N = len(alvo); t = np.zeros(N); i = 0; t_ini = pt[0]; primeira = True; J, PASSO = 32, 16
    per = (pt[min(J, N - 1)] - pt[0]) / min(J, N - 1)
    while i < N - 1:
        k = min(J, N - 1 - i); idx = np.arange(0, k + 1)
        per_f = (pt[i + k] - pt[i]) / k
        PP = per_f * np.arange(0.92, 1.081, 0.002); RR = np.linspace(-0.04, 0.04, 9)
        DD = np.arange(-0.5 * per, 0.5 * per, 0.005) if primeira else np.arange(-0.03, 0.031, 0.005)
        g = PP[:, None, None, None] * (1 + RR[None, :, None, None] * idx / max(k, 1) / 2) * idx + DD[None, None, :, None] + t_ini
        sc = (sinal(g) * w[i:i + k + 1]).sum(-1)
        ts = g[np.unravel_index(np.argmax(sc), sc.shape)]
        passo = PASSO if i + k < N - 1 else k
        t[i:i + passo + 1] = ts[:passo + 1]
        per = ts[passo] - ts[passo - 1]; t_ini = ts[passo]; i += passo; primeira = False
    return t

def acha_entrada(t_prev, raio):
    """subida de energia na voz separada perto de t_prev: 1º quadro que passa (pico − 12 dB) vindo de ≥ 15 dB abaixo"""
    i0, i1 = int((t_prev - raio) / 0.01), int((t_prev + raio) / 0.01)
    if i0 < 40 or i1 + 40 >= len(EV): return None
    pico = EV[i0:i1 + 30].max()
    for i in range(i0, i1):
        if EV[i] > pico - 12 and EV[i - 30:i - 5].max() < pico - 27: return i * 0.01
    return None

def curva_entre(alvo, ta, tb, w):
    """batidas entre duas âncoras: pontas fixas, escolhe a curvatura do andamento"""
    x = np.linspace(0, 1, len(alvo)); melhor = None
    for r in np.linspace(-0.3, 0.3, 61):
        ts = ta + (tb - ta) * (x + r * x * (1 - x))
        sc = float((sinal(ts) * w).sum())
        if melhor is None or sc > melhor[0]: melhor = (sc, ts)
    return melhor[1]

out = []; tot_anc = 0
for a, z, bpc in SEC:
    alvo = np.array([ini[c] + j * du[c] / bpc for c in range(a, z + 1) for j in range(bpc)] + [ini[z] + du[z]])
    w = np.array([1 + np.log1p(peso_at.get(round(x, 3), 0)) for x in alvo])
    pt = np.array([fino_t(x) for x in alvo])
    if a == 919 and out:      # coda: o mapa fino se perde; usa o andamento do prestissimo que veio antes
        p_ant = float(np.median(np.diff(out[-1]['segundos'][-16:])))
        pt = pt[0] + p_ant * np.arange(len(alvo))
    t = grade_janelas(alvo, pt, w)
    # contagem: as âncoras manuais deslocam a grade em batidas inteiras; depois, o resto sub-batida (mediana) é tirado
    anc = {b_: v for b_, v in ANC_MAN.items() if alvo[0] <= b_ <= alvo[-1]}
    if anc:
        per = np.median(np.diff(t)); al = alvo
        da = [(v - float(np.interp(b_, al, t))) / per for b_, v in anc.items()]
        k = int(round(float(np.median(da))))
        if k:
            ext = np.concatenate([t[0] - per * np.arange(abs(k), 0, -1), t, t[-1] + per * np.arange(1, abs(k) + 1)])
            t = ext[abs(k) + k: abs(k) + k + len(t)]
    if not anc and a in INSTRUMENTAL:     # sem voz: só a continuidade importa → pontas presas no mapa fino
        anc = {alvo[0]: pt[0], alvo[-1]: fino_t(alvo[-1]) if a != 441 else ANC_517}
    if len(anc) >= 2:      # com uma âncora só, ela corrige só a contagem (a fase fica com a grade: consoante vem antes do tempo)
        per = np.median(np.diff(t)); bpb = np.median(np.diff(alvo))
        pinos = sorted((int(np.argmin(np.abs(alvo - b_))), v - (b_ - alvo[int(np.argmin(np.abs(alvo - b_)))]) / bpb * per)
                       for b_, v in anc.items())
        novo = t.copy()
        j0, v0 = pinos[0]; novo[:j0 + 1] = t[:j0 + 1] + (v0 - t[j0])
        for (ja, va), (jb, vb) in zip(pinos, pinos[1:]):
            if jb > ja: novo[ja:jb + 1] = curva_entre(alvo[ja:jb + 1], va, vb, w[ja:jb + 1])
        jz, vz = pinos[-1]; novo[jz:] = t[jz:] + (vz - t[jz])
        t = np.maximum.accumulate(novo + np.arange(len(novo)) * 1e-6)
    # limpa saltos: intervalo que foge > 12 % da mediana dos vizinhos vira a mediana; o desvio acumulado é devolvido
    # aos poucos até a próxima âncora (ou espalhado no resto), pra não perder a sincronia
    from scipy.ndimage import median_filter
    ioi = np.diff(t); med = median_filter(ioi, 9, mode='nearest'); ruim = np.abs(ioi / med - 1) > 0.12
    if ruim.any():
        ioi2 = np.where(ruim, med, ioi)
        pinos_j = sorted({int(np.argmin(np.abs(alvo - b_))) for b_ in anc}) or [0]
        t2 = np.concatenate([[t[0]], t[0] + np.cumsum(ioi2)])
        cor = t - t2                       # o que a limpeza deslocou; zera nos pinos e interpola entre eles
        js = sorted(set([0] + pinos_j + [len(t) - 1]))
        t = t2 + np.interp(np.arange(len(t)), js, cor[js])
    erro = [1000 * (float(np.interp(b_, alvo, t)) - v) for b_, v in anc.items()]
    tot_anc += len(anc)
    ioi = np.diff(t); salto = np.max(np.abs(np.diff(ioi)) / ioi[1:]) if len(ioi) > 2 else 0
    print(f'c. {a}–{z}: {len(alvo)} batidas, {60 / np.median(ioi):.0f} bpm, erro nas âncoras {" ".join(f"{x:+.0f}" for x in erro)} ms; ataque nas batidas '
          f'{sinal(t).mean():.2f} × meia batida {sinal(t[:-1] + ioi / 2).mean():.2f}; maior salto de intervalo {100 * salto:.0f} %', flush=True)
    out.append(dict(de=a, ate=z, por_compasso=bpc, batidas=alvo.tolist(), segundos=t.tolist(),
                    ancoras=[[float(b), float(v)] for b, v in sorted(anc.items())]))
json.dump(dict(secoes=out), open(saida, 'w'))
print('âncoras usadas:', tot_anc)
