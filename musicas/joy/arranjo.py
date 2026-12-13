"""A Beat of Joy — Beethoven, 9ª Sinfonia, 4º movimento (do hino em diante), como euphoric/uplifting trance, com as vozes originais
(LSO, London Symphony Chorus, Pappano, 2025) por cima.
Notas: dados/notas.json (leitura da grade do CCARH, feita no Retronator pro "A Bit of Joy": 939 compassos, orquestra +
coro + solistas). Tempo: a faixa segue a GRAVAÇÃO (o maestro): nos trechos com batida, a grade de batidas medida
(batidas.py: grade por janelas + âncoras nas entradas das vozes); no resto, o mapa fino (alinhar_fino.py). Assim a voz
original entra copiada 1:1, no lugar, sem esticar nada.
Render em blocos de 120 s (memória: 24 min não cabem inteiros); cada faixa vai pra disco (saida/joy-faixas/) e a
mistura é feita lendo de lá. Reverb por sobreposição-soma (é linear: o mesmo resultado do inteiro).
v2: sem a intro de 3 min (fanfarra + recitativos): no lugar, um crescendo eletrônico de 24 compassos a 140 bpm com
os riffs da peça (o hino em tutti, c. 165–172, e o acorde da fanfarra) → impacto → 1 tempo de silêncio → o hino (c. 93).
A VOZ É O FOCO: voz mais alta, com presença e compressão; a pista abaixa sozinha quando alguém canta (ducking pelos
contornos da voz) nos synths de harmonia/melodia — bumbo e baixo seguem firmes. Melodia do drop do hino = flauta
(na v1 estava no 1º violino, que ali só acompanha).
Escalada no hino (sem drop até o c. 165): pulso de bumbo abafado já no tema 1, o pad respirando com ele, arpejo com
filtro que abre do tema 1 ao drop, hi-hat no tema 2, bumbo de verdade e baixo no tema 3, riser curto a cada 8 c.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
from scipy.signal import oaconvolve
AQUI = pathlib.Path(__file__).parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / 'motor'))
import sinte as S
SR = S.SR

D = json.load(open(AQUI / 'dados/notas.json'))
du = {int(k): v for k, v in D['duracoes'].items()}; ini = {}; _b = 0
for _n in sorted(du): ini[_n] = _b; _b += du[_n]
ULT = max(du); FIM_B = ini[ULT] + du[ULT]
PARTES = defaultdict(list)
GRUPO = {'Violino I': 'vln1', 'Vln1': 'vln1', 'Violino II': 'vln2', 'Vln2': 'vln2', 'Viola': 'vla', 'Vla': 'vla', 'Vla2': 'vla',
         'Violoncello': 'vc', 'Vc': 'vc', 'Violoncello e Contrabasso': 'vc', 'Contrabasso': 'cb', 'Cb': 'cb',
         'Fl': 'fl', 'Fl2': 'fl', 'Picc': 'fl', 'Ob': 'ob', 'Fg': 'fg', 'Cfg': 'cfg', 'Cfag': 'cfg', 'Cfag.': 'cfg',
         'Trb': 'trb', 'Trb2': 'trb', 'Timp': 'timp', 'S': 'S', 'A': 'A', 'A2': 'A', 'T': 'T', '1. Tenore': 'T', '2. Tenore': 'T',
         '1.T.': 'T', '2.T.': 'T', 'B': 'B', 'B2': 'B', 'sS': 'solo', 'sA': 'solo', 'sT': 'solo', 'sB': 'solo',
         'S. (Solo)': 'solo', 'A. (Solo)': 'solo', 'T. (Solo)': 'solo', 'B. (Solo)': 'solo', 'Brt. Solo': 'solo'}
for p in D['pautas']:
    g = GRUPO.get(p['nome'])
    if g:
        for n, t, d, ms, l, ex in p['notas']:
            for m in ms: PARTES[g].append((n, t, d, m, l))
for g in PARTES: PARTES[g].sort()

# ---------------------------------------------------------------- tempo: segue a gravação
B = json.load(open(AQUI / 'dados/batidas.json'))['secoes']
F = json.load(open(AQUI / 'dados/fino.json'))
fb = np.array([ini[n] for n in F['compassos']] + [FIM_B]); fs = np.array(F['inicio'] + [F['fim']])
pts = []
for s in B: pts += list(zip(s['batidas'], s['segundos']))
pts.sort()
gx = [p[0] for p in pts]; gy = [p[1] for p in pts]
# nos vãos entre seções, o mapa fino, entortado pra encostar nas pontas das grades
XS, YS = [], []
limites = [(s['batidas'][0], s['segundos'][0], s['batidas'][-1], s['segundos'][-1]) for s in B]
prev_b, prev_t = 0.0, float(np.interp(0, fb, fs))
for b0, t0, b1, t1 in limites + [(FIM_B, float(np.interp(FIM_B, fb, fs)), None, None)]:
    if b0 > prev_b:
        xs = fb[(fb > prev_b) & (fb < b0)]
        f0, f1 = float(np.interp(prev_b, fb, fs)), float(np.interp(b0, fb, fs))
        for x in xs:
            fr = (float(np.interp(x, fb, fs)) - f0) / max(f1 - f0, 1e-6)
            XS.append(x); YS.append(prev_t + fr * (t0 - prev_t))
    XS.append(b0); YS.append(t0)
    if b1 is not None:
        sec = next(s for s in B if s['batidas'][0] == b0)
        XS += sec['batidas'][1:]; YS += sec['segundos'][1:]
        prev_b, prev_t = b1, t1
XS = np.array(XS); YS = np.maximum.accumulate(np.array(YS))
INICIO = 93                                    # o hino: o que vem antes (fanfarra + recitativos) virou o crescendo
BPM_I = 140.0; Q_I = 60 / BPM_I; NC_I = 24; L_INTRO = NC_I * 4 * Q_I; SIL_I = Q_I
T93_GRAV = float(np.interp(ini[INICIO], XS, YS))
DESLOC = L_INTRO + SIL_I - T93_GRAV              # gravação → faixa
YS = YS + DESLOC
def T(n, t=0.0): return float(np.interp(ini[n] + t, XS, YS))
def TB(b): return float(np.interp(b, XS, YS))
VOZ_ARQ = AQUI / 'dados/voz-original.wav'
DUR = sf.info(str(VOZ_ARQ)).duration + DESLOC + 6.0

# ---------------------------------------------------------------- forma
SECOES = [(93, 116, 'tema1'), (117, 140, 'tema2'), (141, 164, 'tema3'),
          (165, 208, 'DROP hino'), (209, 216, 'fanfarra'), (217, 237, 'baritono'), (238, 261, 'freude'),
          (262, 309, 'variacoes'), (310, 331, 'DROP cherub'), (332, 375, 'marcha'), (376, 440, 'tenor'),
          (441, 516, 'DROP fuga'), (517, 543, 'transicao'), (544, 594, 'DROP coro'), (595, 657, 'millionen'),
          (658, 760, 'DROP fuga dupla'), (761, 765, 'respiro'), (766, 812, 'elysium'), (813, 816, 'adagio'),
          (817, 835, 'elysium'), (836, 845, 'cadencia'), (846, 852, 'stringendo'), (853, 914, 'DROP prestissimo'),
          (915, 918, 'maestoso'), (919, 939, 'DROP final')]
def secao(n): return next(s for a, b, s in SECOES if a <= n <= b)
NIVEL = {'fanfarra': 1.0, 'recit': 0.55, 'tema1': 0.5, 'tema2': 0.6, 'tema3': 0.75, 'DROP hino': 1.0, 'baritono': 0.55,
         'freude': 0.8, 'variacoes': 0.85, 'DROP cherub': 1.0, 'marcha': 0.65, 'tenor': 0.8, 'DROP fuga': 0.95,
         'transicao': 0.5, 'DROP coro': 1.0, 'millionen': 0.7, 'DROP fuga dupla': 1.0, 'respiro': 0.6, 'elysium': 0.75,
         'adagio': 0.55, 'cadencia': 0.55, 'stringendo': 0.8, 'DROP prestissimo': 1.0, 'maestoso': 1.0, 'DROP final': 1.0}
DROP = {s for s in NIVEL if s.startswith('DROP')}
GROOVE = {'tema3', 'freude', 'variacoes', 'marcha', 'tenor', 'elysium'}
COM_BUMBO = DROP | GROOVE
TERNARIO = lambda n: du[n] in (3, 6) or 332 <= n <= 594 or 658 <= n <= 760     # 6/8 e 6/4: tudo em tercinas
# batidas (o bumbo) por compasso, das grades
BATIDAS = sorted(t + DESLOC for s in B for t in s['segundos'][:-1])
def batidas_de(n):
    a, z = T(n), T(n + 1) if n < ULT else TB(FIM_B)
    return [t for t in BATIDAS if a - 1e-4 <= t < z - 1e-4]

# ---------------------------------------------------------------- harmonia por batida (pro pad, arpejo e baixo)
TONAIS = ['vln1', 'vln2', 'vla', 'vc', 'cb', 'fl', 'ob', 'fg', 'cfg', 'trb', 'S', 'A', 'T', 'B', 'solo']
POR_C = defaultdict(list)
for g in TONAIS:
    for n, t, d, m, l in PARTES[g]: POR_C[n].append((g, t, d, m))
def harmonia(n, a, z):
    """(baixo, [classes]) do trecho [a, z) do compasso n (em semínimas)"""
    peso = defaultdict(float); graves = []
    for g, t, d, m in POR_C[n]:
        if t >= z or t + d <= a: continue
        peso[m % 12] += min(z, t + d) - max(a, t)
        if g in ('vc', 'cb', 'cfg', 'fg', 'B'): graves.append(m)
    if not peso: return None
    baixo = min(graves) if graves else min(m for g, t, d, m in POR_C[n] if not (t >= z or t + d <= a))
    pcs = [baixo % 12] + [p for p in sorted(peso, key=peso.get, reverse=True) if p != baixo % 12][:3]
    return baixo, pcs
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- eventos
RNG = np.random.default_rng(9)
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []
def linha(g, n0=INICIO, n1=ULT):
    """notas do grupo g (junta ligaduras), com tempo em segundos"""
    out = []; aberta = {}
    for n, t, d, m, l in PARTES[g]:
        if not n0 <= n <= n1: continue
        a, z = T(n, t), T(n, t + d) if t + d <= du[n] + 1e-6 else TB(ini[n] + t + d)
        k = aberta.pop(m, None)
        if k is not None and abs(out[k][2] - a) < 0.03: out[k] = (out[k][0], out[k][1], z, m)
        else: out.append((n, a, z, m)); k = len(out) - 1
        if l: aberta[m] = k
    return out

def piano(m, dur, vel=1.0):
    f = S.mtof(m); tau = float(np.clip(2.6 * (261 / f) ** 0.6, 0.35, 6)); rel = 0.18
    n = int((min(dur, tau * 2.5) + rel) * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 12000: break
        s += (1 / k ** 1.1) * (0.6 + 0.4 * vel) * (np.sin(2 * np.pi * fk * tt) + np.sin(2 * np.pi * fk * 1.0015 * tt)) * np.exp(-tt * k ** 0.6 / tau)
    s += 0.15 * S.lp(RNG.standard_normal(n), 2500) * np.exp(-tt / 0.01)
    env = np.minimum(1, tt / 0.003) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / (rel / 3)))
    return np.tanh(0.6 * s * env) * vel
def falante(m, dur, vel=1.0):
    """o recitativo dos baixos como synth: serra dupla com filtro que 'fala' (abre no ataque, vogal no meio)"""
    n = int((dur + 0.3) * SR); tt = np.arange(n) / SR; f = S.mtof(m)
    x = S.serra(f, n) + S.serra(f * 1.004, n) + 0.5 * S.seno(f / 2, n)
    fc = 350 + 1600 * np.exp(-tt / 0.12) + 500 * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * tt))
    x = S.lp_var(x[:, None], fc, q=2.2, bloco=128)[:, 0]
    env = np.minimum(1, tt / 0.02) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.08))
    return np.tanh(1.2 * x * env) * vel
def sino(m, vel=1.0):
    """sininho (as madeiras nos trechos leves): FM curtinho"""
    n = int(1.6 * SR); tt = np.arange(n) / SR; f = S.mtof(m)
    x = np.sin(2 * np.pi * f * tt + 2.2 * np.exp(-tt / 0.25) * np.sin(2 * np.pi * f * 3.5 * tt))
    return x * np.exp(-tt / 0.45) * np.minimum(1, tt / 0.002) * vel

# 1) melodias
MELODIA = [(93, 116, 'vc', 12), (117, 140, 'vla', 0), (141, 164, 'vln1', 0), (165, 208, 'fl', -12), (441, 516, 'vln1', 0),
           (919, 939, 'vln1', 0)]
def topo(g, a, z):
    """só a nota mais aguda de cada ataque (a melodia, sem as terças e oitavas das madeiras)"""
    por_t = {}
    for n, t0, t1, m in linha(g, a, z):
        k = round(t0, 3)
        if k not in por_t or m > por_t[k][3]: por_t[k] = (n, t0, t1, m)
    return [por_t[k] for k in sorted(por_t)]
for a, z, g, oit in MELODIA:
    for n, t0, t1, m in topo(g, a, z):
        s = secao(n); v = NIVEL[s]; dur = t1 - t0
        if s in ('tema1', 'tema2'): ev('piano', t0, piano, m + oit, dur, 0.85 * v, pan=0.1)
        elif s == 'tema3': ev('pluck', t0, S.nota_pluck, m, v, 0.18 + 0.15 * min(dur, 1), pan=0.15); ev('piano', t0, piano, m, dur, 0.5 * v)
        else:
            ev('lead', t0, S.nota_lead, m + oit, max(dur * 0.92, 0.08), v)
            ev('lead', t0, S.nota_lead, m + oit + 12, max(dur * 0.92, 0.08), 0.45 * v, pan=0.2)
# recitativos: os baixos falam
for g in ('vc', 'cb'):
    for n, t0, t1, m in []:      # v2: sem os recitativos dos baixos (a intro saiu; no do barítono, a voz manda)
        if g == 'cb' and any(abs(x[1] - t0) < 0.02 for x in linha('vc', n, n)): continue
        ev('falante', t0, falante, m + (12 if g == 'cb' else 0), t1 - t0, 0.8 * NIVEL[secao(n)])
# citações e trechos lentos: cordas como cordas, madeiras como sino, trombone como metais
LENTOS = {'recit', 'baritono', 'millionen', 'respiro', 'adagio', 'cadencia', 'transicao', 'maestoso', 'fanfarra'}
for g, pan in (('vln1', 0.3), ('vln2', 0.2), ('vla', -0.2), ('vc', -0.3)):
    for n, t0, t1, m in linha(g):
        s = secao(n)
        if s in LENTOS and not (s == 'recit' and g == 'vc'):
            ev('cordas', t0, S.nota_arco, m, max(t1 - t0, 0.1) * 0.97, NIVEL[s], pan=pan)
for g in ('fl', 'ob'):
    for n, t0, t1, m in linha(g):
        s = secao(n)
        if s in LENTOS or s in ('tema2', 'tema3'): ev('sino', t0, sino, m, 0.5 * NIVEL[s], pan=0.4 if g == 'fl' else -0.4)
for n, t0, t1, m in linha('trb'):
    s = secao(n)
    if s in LENTOS or s in DROP: ev('metais', t0, S.nota_metais, m, max(t1 - t0, 0.1) * 0.95, NIVEL[s], pan=-0.2)
for n, t0, t1, m in linha('timp'): ev('timpano', t0, S.timpano, m, NIVEL[secao(n)])
# o coro sintetizado: de apoio, embaixo da voz original
for g, pan in (('S', 0.2), ('A', -0.2), ('T', 0.1), ('B', -0.1)):
    for n, t0, t1, m in linha(g):
        ev('coro', t0, S.nota_coro, m, max(t1 - t0, 0.1) * 0.95, NIVEL[secao(n)], pan=pan)

# 2) a pista: por batida
ARP16 = [0, 1, 2, 3, 2, 1, 2, 3]
GATE_JAN = []
for n in range(INICIO, ULT + 1):
    s = secao(n); v = NIVEL[s]; bts = batidas_de(n); tern = TERNARIO(n)
    nb = len(bts)
    if s in COM_BUMBO and nb:
        per = (T(n + 1) - T(n)) / nb if n < ULT else 0.4
        for j, tb in enumerate(bts):
            if s == 'tema3': ev('bumbo', tb, S.bumbo, 0.6 + 0.3 * (n - 141) / 24); KICKS.append(tb)
            else: ev('bumbo', tb, S.bumbo_duro if s in DROP else S.bumbo, 1.0 if s in DROP else 0.85); KICKS.append(tb)
            ev('aberto', tb + per / 2, S.chimbal, True, 0.55 * v, pan=-0.2)
            sub = 3 if tern else 4
            for k in range(1, sub):
                if s in DROP or s in ('variacoes', 'tenor'): ev('chimbal', tb + per * k / sub, S.chimbal, False, 0.3 + 0.1 * (k % 2), pan=0.25)
            if (s in DROP or s in ('freude', 'variacoes', 'tenor')) and (j % 2 == 1): ev('palma', tb, S.palma, 0.9 * v)
            # baixo rolante: nas subdivisões depois do bumbo
            q = du[n] / nb; h = harmonia(n, j * q, (j + 1) * q)
            if h:
                bm = em(h[0] % 12, 33)
                for k in range(1, sub): ev('baixo', tb + per * k / sub, S.nota_baixo, bm, per / sub * 0.85, v)
    elif s in ('tema1', 'tema2') and nb:          # a escalada: o pulso já está lá, abafado
        per = (T(n + 1) - T(n)) / nb
        for j, tb in enumerate(bts):
            ev('bumbof', tb, S.bumbo, 0.45 if s == 'tema1' else 0.7); KICKS.append(tb)
            if s == 'tema2': ev('aberto', tb + per / 2, S.chimbal, True, 0.3 + 0.2 * (n - 117) / 24, pan=-0.2)
    # harmonia por meio compasso (ou batida, nos de 2): pad, gate e arpejo
    nh = 2 if du[n] >= 3 else 1
    for h_ in range(nh):
        a, z = du[n] * h_ / nh, du[n] * (h_ + 1) / nh
        h = harmonia(n, a, z)
        if not h: continue
        t0 = T(n, a); t1 = T(n, z) if z < du[n] else (T(n + 1) if n < ULT else t0 + 1)
        dur = t1 - t0
        vs = [em(h[1][0], 45)] + sorted(em(p, 57) for p in h[1][1:])
        if s in DROP:
            for m in vs + [vs[-1] + 12]: ev('gate', t0, S.nota_pad, m, dur * 0.98, 0.8, 0.01, 0.15)
        elif s not in ('fanfarra',):
            for m in vs: ev('pad', t0, S.nota_pad, m, dur, 0.5 * v, 0.4 if s in GROOVE else 0.9, 1.2)
        if s in DROP or s in GROOVE or s in ('stringendo', 'tema1', 'tema2'):
            notas = sorted(em(p, 64) for p in h[1][:4]); notas = notas + [notas[0] + 12]
            passos = 6 if tern else 8
            for k in range(passos * (1 if nh == 2 else 2)):
                tk = t0 + dur * k / (passos * (1 if nh == 2 else 2))
                ev('arpf' if s in ('tema1', 'tema2', 'tema3') else 'arp', tk, S.nota_pluck, notas[ARP16[k % 8] % len(notas)],
                   0.6 * v if s != 'tema1' else 0.75, 0.14, pan=0.35 * (1 if k % 2 else -1))
        if s in ('recit', 'millionen', 'baritono', 'cadencia', 'transicao', 'adagio', 'respiro', 'maestoso'):
            ev('sub', t0, S.nota_baixo, em(h[0] % 12, 28), dur * 0.95, 0.6 * v)
    if s in DROP: GATE_JAN.append((T(n), T(n + 1) if n < ULT else T(n) + 1, TERNARIO(n), (T(n + 1) - T(n)) / max(nb, 1) if n < ULT else 0.4))

# fanfarras: os acordes da orquestra viram golpes de supersaw + impacto
for a, z in ((209, 216),):
    vistos = set()
    for g in ('vln1', 'vln2', 'vla', 'fl', 'ob', 'trb', 'vc', 'cb'):
        for n, t0, t1, m in linha(g, a, z):
            ev('golpe', t0, S.nota_pad, m, max(t1 - t0, 0.12) * 0.9, 0.8, 0.005, 0.3, pan=(m % 7 - 3) * 0.1)
            if round(t0, 1) not in vistos and t1 - t0 > 0.25:
                vistos.add(round(t0, 1)); ev('fx', t0, S.impacto, 0.7); ev('pratos', t0, S.prato, 0.5)
# entradas grandes: prato + impacto; risers antes
ENTRADAS = [(141, 8), (165, 16), (238, 8), (310, 16), (376, 8), (441, 16), (544, 26), (658, 16), (853, 7), (919, 4)]
for n, nc in ENTRADAS:
    t = T(n); ev('pratos', t, S.prato, 0.9); ev('fx', t, S.impacto, 0.9)
    t_ini = T(n - nc); ev('fx', t_ini, S.subida, t - t_ini, 1.0)
    k = 0; nb_ = max(1, int((t - t_ini) / 0.2))
    while k < nb_:
        fr = k / nb_; ev('rufo', t_ini + (t - t_ini) * fr, S.caixa, 0.15 + 0.85 * fr ** 1.4); k += 1 if fr < 0.5 else 1
for n in range(INICIO, ULT + 1):
    if secao(n) in DROP and n > 1 and secao(n - 1) == secao(n) and (n - next(a for a, b, s in SECOES if s == secao(n) and a <= n <= b)) % 8 == 0:
        ev('pratos', T(n), S.prato, 0.7)
# risers curtos a cada 8 compassos na escalada do hino
for n in (101, 109, 125, 133, 149, 157):
    ev('fx', T(n - 4), S.subida, T(n) - T(n - 4), 0.25 + 0.5 * (n - 101) / 56); ev('pratos', T(n), S.prato, 0.25 + 0.3 * (n - 101) / 56)
for n in (117, 141): ev('pratos', T(n), S.prato, 0.6); ev('fx', T(n), S.impacto, 0.5)
# o acorde final (Ré maior) depois do último compasso
TF = TB(FIM_B)
for m in (38, 50, 57, 62, 66, 69, 74): ev('gate', TF, S.nota_pad, m, 4.0, 0.9, 0.005, 3.0)
for m in (74, 78, 81): ev('lead', TF, S.nota_lead, m, 3.5, 0.9)
ev('sub', TF, S.nota_baixo, 26, 3.5, 1.0); ev('fx', TF, S.impacto, 1.0); ev('pratos', TF, S.prato, 1.0); ev('bumbo', TF, S.bumbo_duro, 1.0)
# ---------------------------------------------------------------- o crescendo (no lugar da intro)
RIFF = [(n, t, d, m) for n, t, d, m, l in PARTES['fl'] if 165 <= n <= 172]
mel = {}
for n, t, d, m in RIFF:
    k = (n, t)
    if k not in mel or m > mel[k][1]: mel[k] = (d, m)
HARM_I = [harmonia(165 + c, h * 2, h * 2 + 2) for c in range(8) for h in range(2)]
FANF = sorted({m for g in ('fl', 'ob', 'trb', 'vla', 'vc') for n, t, d, m, l in PARTES[g] if n == 1 and t == 0})
def TI(c, b=0.0): return (c * 4 + b) * Q_I
for c in range(NC_I):
    vol = 0.35 + 0.65 * (c / (NC_I - 1)) ** 1.2; fase = c // 8; cc = c % 8
    for k in range(4):
        tb = TI(c, k)
        if c >= 4:
            ev('bumbof' if fase == 0 else 'bumbo', tb, S.bumbo if fase < 2 else S.bumbo_duro, 0.6 + 0.4 * vol); KICKS.append(tb)
        if fase >= 1:
            ev('aberto', tb + Q_I / 2, S.chimbal, True, 0.5 * vol, pan=-0.2)
            h = HARM_I[cc * 2 + k // 2]
            if h:
                for j in (1, 2, 3): ev('baixo', tb + Q_I * j / 4, S.nota_baixo, em(h[0] % 12, 33), Q_I / 4 * 0.85, vol)
        if fase == 2:
            for j in (1, 2, 3): ev('chimbal', tb + Q_I * j / 4, S.chimbal, False, 0.3 + 0.1 * (j % 2), pan=0.25)
            if k % 2: ev('palma', tb, S.palma, 0.9 * vol)
    for h_ in range(2):
        h = HARM_I[cc * 2 + h_]
        if not h: continue
        t0 = TI(c, 2 * h_); vs = [em(h[1][0], 45)] + sorted(em(p, 57) for p in h[1][1:])
        if fase < 2:
            for m in vs: ev('pad', t0, S.nota_pad, m, 2 * Q_I, 0.6 * vol, 0.3, 1.0)
        else:
            for m in vs + [vs[-1] + 12]: ev('gate', t0, S.nota_pad, m, 2 * Q_I * 0.98, 0.8, 0.01, 0.15)
        if fase >= 1:
            notas = sorted(em(p, 64) for p in h[1][:4]); notas = notas + [notas[0] + 12]
            for k in range(8): ev('arp', t0 + k * Q_I / 4, S.nota_pluck, notas[ARP16[k] % len(notas)], 0.6 * vol, 0.14, pan=0.35 * (1 if k % 2 else -1))
    for (n, t), (d, m) in mel.items():
        if n - 165 != cc: continue
        a, dur = TI(c, t), d * Q_I
        if fase == 0: ev('pluck', a, S.nota_pluck, m - 12, 0.7 * vol, 0.2)
        elif fase == 1: ev('piano', a, piano, m - 12, dur, 0.8 * vol); ev('pluck', a, S.nota_pluck, m, 0.5 * vol, 0.16)
        else: ev('lead', a, S.nota_lead, m - 12, max(dur * 0.92, 0.08), vol); ev('lead', a, S.nota_lead, m, max(dur * 0.92, 0.08), 0.45 * vol, pan=0.2)
    if fase == 2 and cc in (0, 4):      # as pedradas: o acorde da fanfarra do Beethoven
        for m in FANF: ev('golpe', TI(c), S.nota_pad, m, 2 * Q_I, 0.9, 0.005, 0.4, pan=(m % 7 - 3) * 0.1)
        ev('fx', TI(c), S.impacto, 0.8); ev('pratos', TI(c), S.prato, 0.8)
GATE_JAN.append((TI(16), TI(24), False, Q_I))
ev('fx', TI(16), S.subida, TI(24) - TI(16), 1.0)
for k in range(64):
    fr = k / 64; ev('rufo', TI(16) + fr * (TI(24) - TI(16)), S.caixa, 0.15 + 0.85 * fr ** 1.4)
ev('fx', TI(8), S.subida, TI(16) - TI(8), 0.5)
FIM_I = L_INTRO                                   # depois: 1 tempo de silêncio e o hino
ev('pratos', FIM_I, S.prato, 0.0)
KICKS.sort()
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); eventos:', {k: len(v) for k, v in EV.items()}, flush=True)
for a, b, s in SECOES:
    if a == INICIO or SECOES[[x[0] for x in SECOES].index(a) - 1][2] != s:
        t = T(a); print(f'  {int(t // 60)}:{t % 60:04.1f}  c. {a}  {s}')
import os
if os.environ.get('SECO'): sys.exit(0)

# ---------------------------------------------------------------- curvas globais (por bloco, sob demanda)
def gate_em(a, n):
    """trance gate dos drops: n amostras a partir de a s; picota em semicolcheias (4/4) ou tercinas"""
    b = a + n / SR; tt = a + np.arange(n) / SR; g = np.ones(n, dtype=np.float32)
    P4 = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=np.float32); P3 = np.array([1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1], dtype=np.float32)
    for x0, x1, tern, per in GATE_JAN:
        if x1 < a or x0 > b: continue
        i0, i1 = max(0, int((x0 - a) * SR)), min(n, int((x1 - a) * SR))
        sub = 3 if tern else 4; pad = P3 if tern else P4
        pos = (tt[i0:i1] - x0) / (per / sub)
        g[i0:i1] = pad[pos.astype(int) % len(pad)] * ((pos % 1) < 0.8)
    return np.clip(S.lp(g.astype(np.float64), 250), 0, 1).astype(np.float32)

def curva_arp(a, n):
    """o filtro do arpejo na escalada: fechado no tema 1, abrindo até escancarar no drop do hino"""
    xs = [T(93), T(117), T(141), T(165) - 0.05, T(165) + 1]; ys = [350, 900, 2200, 9000, 9000]
    tt = a + np.arange(n) / SR
    return np.exp(np.interp(tt, xs, np.log(ys)))

# ---------------------------------------------------------------- render em blocos → disco
BLOCO, ANTES = 120.0, 15.0
NA = int(DUR * SR)
PASTA = RAIZ / 'saida/joy-faixas'; PASTA.mkdir(parents=True, exist_ok=True)
def sc(x, a, prof, solta=0.12):
    return S.sidechain(x, [k - a for k in KICKS if a <= k < a + len(x) / SR], prof, solta)
CADEIA = {   # faixa: (processamento(x, a), nível de referência dB, envio de reverb)
    'piano': (lambda x, a: x, -19, 0.5),
    'pluck': (lambda x, a: sc(S.hp(x, 200), a, 0.5), -21, 0.35),
    'lead': (lambda x, a: sc(S.delay_pingpong(S.hp(x, 250), 0.3, 0.25, corte=4500), a, 0.35), -16, 0.4),
    'falante': (lambda x, a: S.hp(x, 40), -19, 0.45),
    'cordas': (lambda x, a: x, -21, 0.5),
    'sino': (lambda x, a: S.delay_pingpong(x, 0.27, 0.3, corte=6000), -24, 0.5),
    'metais': (lambda x, a: x, -21, 0.45),
    'timpano': (lambda x, a: x, -20, 0.4),
    'coro': (lambda x, a: S.lp(S.hp(S.formante_aah(x), 150), 2500), -33, 0.6),
    'bumbo': (lambda x, a: np.tanh(1.5 * x), -14, 0.0),
    'bumbof': (lambda x, a: S.lp(x, 400), -19, 0.0),
    'aberto': (lambda x, a: x, -27, 0.1),
    'chimbal': (lambda x, a: x, -30, 0.0),
    'palma': (lambda x, a: x, -21, 0.3),
    'baixo': (lambda x, a: sc(0.75 * S.lp(x, 230) + 0.3 * S.distorcao(x, 6, 2400, 70), a, 0.6, 0.1), -17, 0.0),
    'sub': (lambda x, a: S.lp(x, 200), -22, 0.0),
    'gate': (lambda x, a: sc(S.hp(x, 140), a, 0.35) * gate_em(a, len(x))[:, None], -19, 0.35),
    'pad': (lambda x, a: sc(x, a, 0.45), -24, 0.6),
    'arp': (lambda x, a: sc(S.hp(x, 300), a, 0.45), -24, 0.3),
    'arpf': (lambda x, a: sc(S.lp_var(S.hp(x, 200), curva_arp(a, len(x)), q=1.8), a, 0.45), -23, 0.4),
    'golpe': (lambda x, a: S.hp(x, 80), -17, 0.5),
    'fx': (lambda x, a: S.lp(x, 9000), -23, 0.25),
    'pratos': (lambda x, a: x, -24, 0.2),
    'rufo': (lambda x, a: x, -23, 0.2),
}
EV_ORD = {k: sorted(v, key=lambda e: e[0]) for k, v in EV.items()}
EST = {}   # energia por 0,1 s de cada faixa (pro ganho de referência)
for nome in CADEIA:
    evs = EV_ORD.get(nome, [])
    if not evs: continue
    mm = np.lib.format.open_memmap(PASTA / f'{nome}.npy', mode='w+', dtype=np.float32, shape=(NA, 2))
    t0s = np.array([e[0] for e in evs])
    a = 0.0
    while a < DUR:
        b = min(DUR, a + BLOCO); a0 = max(0.0, a - ANTES)
        buf = np.zeros((int((b - a0) * SR) + SR, 2))
        i0, i1 = np.searchsorted(t0s, a0 - 12), np.searchsorted(t0s, b)
        for t0, fn, args, pan, g in evs[i0:i1]:
            x = np.asarray(fn(*args)); j = int((t0 - a0) * SR)
            if j < 0:
                if j + len(x) <= 0: continue
                x = x[-j:]; j = 0
            S.somar(buf, x, j / SR, pan, g)
        y = np.asarray(CADEIA[nome][0](buf, a0), dtype=np.float32)
        k0 = int((a - a0) * SR); k = min(int((b - a) * SR), NA - int(a * SR))
        mm[int(a * SR):int(a * SR) + k] = y[k0:k0 + k]
        a = b
    mm.flush()
    h = int(0.1 * SR); en = np.array([float(np.mean(mm[i:i + h] ** 2)) for i in range(0, NA, h)])
    EST[nome] = en; del mm
    print('  faixa', nome, flush=True)

# ---------------------------------------------------------------- mistura (lendo do disco) + a voz original
def ganho_ref(en, ref_db):
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
GAN = {nome: ganho_ref(EST[nome], CADEIA[nome][1]) for nome in EST}
voz, _ = sf.read(str(VOZ_ARQ), dtype='float32')
i_voz = int(-DESLOC * SR)                          # a gravação começa antes (a intro dela saiu)
voz = voz[i_voz:] if i_voz > 0 else np.concatenate([np.zeros((-i_voz, 2), dtype=np.float32), voz])
voz = S.pico(S.hp(voz, 90), 3200, 3.5, 0.8)        # presença (dicção)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1), 6).clip(1e-10))
ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz = (voz * np.minimum(2.0, (nv / ref) ** -0.4)[:, None]).astype(np.float32)   # compressão: segura o nível
# contorno da voz (100 Hz) → ducking da pista: até −6 dB nos synths quando alguém canta
cont = nv[::441]; cont = np.clip(np.log10(cont / ref + 1e-6) * 2 + 1, 0, 1)
cont = np.convolve(cont, np.ones(25) / 25, 'same')
def duck(i, j, prof):
    c = np.interp(np.arange(i, j) / SR * 100, np.arange(len(cont)), cont, right=0)
    return (1 - prof * c).astype(np.float32)[:, None]
DUCK = {'pad': 0.5, 'gate': 0.55, 'arp': 0.5, 'lead': 0.5, 'cordas': 0.45, 'coro': 0.3, 'golpe': 0.4, 'pluck': 0.45,
        'piano': 0.4, 'sino': 0.5, 'metais': 0.45, 'pratos': 0.2, 'palma': 0.2, 'aberto': 0.25, 'chimbal': 0.25}
hv = int(0.1 * SR); env_v = np.array([float(np.mean(voz[i:i + hv] ** 2)) for i in range(0, len(voz), hv)])
g_voz = ganho_ref(env_v, -12.5)
mix = np.lib.format.open_memmap(PASTA / '_mix.npy', mode='w+', dtype=np.float32, shape=(NA, 2))
envio = np.lib.format.open_memmap(PASTA / '_envio.npy', mode='w+', dtype=np.float32, shape=(NA, 2))
PASSO = int(60 * SR); EN_ENV = []
mms = {nome: np.load(PASTA / f'{nome}.npy', mmap_mode='r') for nome in EST}
for i in range(0, NA, PASSO):
    j = min(NA, i + PASSO); acc = np.zeros((j - i, 2), dtype=np.float32); env = np.zeros_like(acc)
    for nome, mm in mms.items():
        x = mm[i:j] * np.float32(GAN[nome])
        if nome in DUCK: x = x * duck(i, j, DUCK[nome])
        acc += x
        if CADEIA[nome][2]: env += np.float32(CADEIA[nome][2]) * x
    k = max(0, min(j, len(voz)) - i)
    if k:
        xv = voz[i:i + k] * np.float32(g_voz); acc[:k] += xv; env[:k] += np.float32(0.25) * xv
    mix[i:j] = acc; envio[i:j] = env
    EN_ENV += [float(np.mean(env[q:q + hv] ** 2)) for q in range(0, len(env), hv)]
print('sala…', flush=True)
# reverb por sobreposição-soma com UMA resposta ao impulso
nr = int(3.5 * SR); tt = np.arange(nr) / SR
ir = np.random.default_rng(3).standard_normal((nr, 2)) * np.exp(-tt / (3.5 / 6.9))[:, None]
ir = S.lp(ir, 6500); ir = np.concatenate([np.zeros((int(0.03 * SR), 2)), ir]) / np.sqrt(np.sum(ir ** 2) / 2)
ir = ir.astype(np.float32); LIR = len(ir)
g_rev = ganho_ref(np.array(EN_ENV), -20)     # o retorno da sala a −20 dB de referência (como o ganho_ref do inteiro)
cauda = np.zeros((LIR, 2), dtype=np.float32)
for i in range(0, NA, PASSO):
    j = min(NA, i + PASSO); x = np.asarray(envio[i:j])
    y = np.stack([oaconvolve(x[:, c], ir[:, c]) for c in range(2)], 1).astype(np.float32)
    y[:LIR] += cauda[:min(LIR, len(y))]
    cauda = np.zeros((LIR, 2), dtype=np.float32); resto = y[j - i:]; cauda[:len(resto)] = resto
    mix[i:j] += y[:j - i] * np.float32(g_rev)
print('master…', flush=True)
# master em blocos: passa-alta, compressão lenta (nível relativo ao percentil 90 global), saturação
niv = []
for i in range(0, NA, PASSO):
    j = min(NA, i + PASSO); a0 = max(0, i - SR)
    x = S.hp(np.asarray(mix[a0:j], dtype=np.float64), 28)
    niv.append(np.sqrt(S.lp(x ** 2, 8).clip(1e-9))[i - a0::441, 0])
P90 = float(np.percentile(np.concatenate(niv), 90))
pico = 0.0; cru_ant = None
for i in range(0, NA, PASSO):
    j = min(NA, i + PASSO)
    cru = np.asarray(mix[i:j], dtype=np.float64)
    x = np.concatenate([cru_ant, cru]) if cru_ant is not None else cru; k0 = len(x) - len(cru)
    cru_ant = cru[-SR:].copy()
    x = S.hp(x, 28); nivel = np.sqrt(S.lp(x ** 2, 8).clip(1e-9))
    x = (x * np.minimum(1, (nivel / (P90 + 1e-9)) ** -0.35))[k0:]
    mix[i:j] = x.astype(np.float32); pico = max(pico, float(np.max(np.abs(x))))
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
for i in range(0, NA, PASSO):
    j = min(NA, i + PASSO); x = np.asarray(mix[i:j], dtype=np.float64) / (pico + 1e-9)
    x = np.tanh(1.3 * x) / np.tanh(1.3)
    w.writeframes((x * 32767 * 0.9).astype(np.int16).tobytes())
w.close()
print('ok', sys.argv[1], f'{NA / SR:.1f} s')
# energia por seção
def db(a, b):
    x = np.asarray(mix[int(a * SR):int(b * SR)], dtype=np.float64) / (pico + 1e-9); return 10 * np.log10(np.mean(x ** 2) + 1e-12)
for a, b, s in SECOES:
    print(f'  c. {a:3d}–{b:3d} {s:18s} {db(T(a) + 0.05, (T(b + 1) if b < ULT else TB(FIM_B)) - 0.05):6.1f} dB')
