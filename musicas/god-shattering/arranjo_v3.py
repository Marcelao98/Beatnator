"""God-Shattering Star (Takeru Kanazaki, Fire Emblem: Three Houses) — EPIC HARD TRANCE no andamento original (♩ = 166).
v2 = v1 + a pegada de RAVE: hoover dobrando o tema, rave stabs (as pedradas), acid 303, palmas, bumbo mais sujo, sirene.
v3 = v2 com a VOZ DA ORIGINAL (o coro da OST, separado com demucs: separar_voz.sh) + uma 8ª abaixo, e a música INTEIRA
(os dois giros, como na OST: no 2º giro o coro canta por cima do drop 1). O tempo segue a gravação: c. 23 em diante
a 1,44 s por compasso (♩ = 166,7) e a abertura pelos golpes medidos na gravação, pra a voz cair no lugar.
Dados: dados/partes.json, lido do PDF do Noteflight por ler_pdf.py (15 partes, 325 c.; 99,35 % dos compassos fecham).
A peça já tem a forma da pista: a ordem do Kanazaki fica, trocando a roupa — metais → leads supersaw, trombone →
serra rasgada, contrabaixo → baixo galopando em tercinas (a pulsação dele é ternária), piano → pluck, cordas →
supersaw picotado, coro → coro; bumbo reto distorcido por cima da bateria da partitura.
Ordem: c. 1–161 (o 1º giro até onde os dois giros são iguais) → c. 312–324 (o final do 2º giro) → golpe final em Fá♯ m.
1 tempo de silêncio antes dos drops (c. 37, 85, 123).
Uso: python arranjo_v3.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S

P = {p['nome']: p['notas'] for p in json.load(open(AQUI / 'dados/partes.json'))['pautas']}
ORDEM = list(range(1, 325))
# onde cada compasso cai na gravação: a abertura pelos golpes medidos (tempo da partitura → segundos), depois grade fixa
ANCORAS = [(0, 0.26), (10, 4.37), (22, 10.36), (24, 11.26), (34, 16.25), (36, 17.16), (52, 22.49), (62, 27.65),
           (64, 28.51), (74, 33.65), (76, 34.5), (86, 39.75), (88, 40.63)]
BARRA = 1.44
def REC(n, b=0.0):
    x = (n - 1) * 4 + b
    if x >= 88: return 40.63 + (x - 88) / 4 * BARRA
    return float(np.interp(x, *zip(*ANCORAS)))
def q(n): return (REC(n, 4) - REC(n, 0)) / 4
SECOES = [(1, 10, 'abertura'), (11, 14, 'golpes'), (15, 22, 'coro'), (23, 28, 'entrada'), (29, 36, 'groove'),
          (37, 52, 'DROP 1'), (53, 56, 'respiro'), (57, 72, 'tema B'), (73, 84, 'build 1'), (85, 104, 'DROP 2'),
          (105, 116, 'breakdown'), (117, 122, 'build 2'), (123, 136, 'DROP 3'), (137, 152, 'ponte'),
          (153, 161, 'build final'), (162, 178, 'volta'),
          (187, 202, 'DROP 1 ²'), (203, 206, 'respiro ²'), (207, 222, 'tema B ²'), (223, 234, 'build 1 ²'),
          (235, 254, 'DROP 2 ²'), (255, 266, 'breakdown ²'), (267, 272, 'build 2 ²'), (273, 286, 'DROP 3 ²'),
          (287, 302, 'ponte ²'), (303, 311, 'build final ²'), (312, 319, 'FINAL'), (320, 324, 'fim')]
SECOES.append((179, 186, 'groove ²')); SECOES.sort()
def rotulo(n): return next(s for a, b, s in SECOES if a <= n <= b)
def secao(n): return rotulo(n).replace(' ²', '')
def base(n): return n - 150 if 179 <= n <= 311 else n
COM_BUMBO = {'groove', 'DROP 1', 'tema B', 'build 1', 'DROP 2', 'DROP 3', 'ponte', 'build final', 'FINAL'}
DROP = {'DROP 1', 'DROP 2', 'DROP 3', 'FINAL'}
NIVEL = {'abertura': 0.85, 'golpes': 1.0, 'coro': 0.6, 'entrada': 0.7, 'groove': 0.85, 'DROP 1': 1.0, 'respiro': 0.6,
         'tema B': 0.68, 'build 1': 0.85, 'DROP 2': 1.0, 'breakdown': 0.6, 'build 2': 0.62, 'DROP 3': 1.0, 'ponte': 0.72,
         'build final': 0.9, 'volta': 0.7, 'FINAL': 1.0, 'fim': 0.9}
SILENCIO_ANTES = {37, 85, 123, 187, 235, 273}
ALVOS = ((29, 8), (37, 16), (85, 16), (123, 24), (179, 8), (187, 16), (235, 16), (273, 24), (312, 12))

# ---------------------------------------------------------------- tempo
T0 = {}; SIL = []; t = 0.0
for n in ORDEM:
    if n in SILENCIO_ANTES: SIL.append((t, t + q(n))); t += q(n)
    T0[n] = t; t += 4 * q(n)
T_FIM = t
PROX = {a: b for a, b in zip(ORDEM, ORDEM[1:])}
def T(n, b):
    """tempo em segundos do compasso n, tempo b (pode passar do fim do compasso: segue a ORDEM)"""
    while b > 4 + 1e-6 and n in PROX: b -= 4; n = PROX[n]
    if b > 4 + 1e-6: return T0[n] + 4 * q(n) + (b - 4) * q(n)
    return T0[n] + b * q(n)
def linha(nome):
    """(n, t, d, midi) com as ligaduras juntadas (dentro da ORDEM)"""
    out = []; aberta = {}
    for n, tt, d, ms, liga, ex in sorted(P[nome], key=lambda e: (e[0], e[1])):
        if n not in T0: continue
        for m in ms:
            k = aberta.get(m)
            if k is not None and abs(T(out[k][0], out[k][1] + out[k][2]) - T(n, tt)) < 0.02:
                out[k] = (out[k][0], out[k][1], out[k][2] + d, m)
            else: out.append((n, tt, d, m)); k = len(out) - 1
            if liga: aberta[m] = k
            else: aberta.pop(m, None)
    return out

# ---------------------------------------------------------------- harmonia por meio compasso (pro pad)
TONAIS = ['Trompa', 'Trompete', 'Trombone', 'Tenor', 'Violino', 'Viola', 'Cello', 'Contrabaixo', 'Piano D', 'Piano E']
HARM = {}
for n in ORDEM:
    for h in (0, 1):
        a, b = 2 * h, 2 * h + 2; peso = defaultdict(float); grave = []
        for nome in TONAIS:
            for nn, tt, d, ms, l, ex in P[nome]:
                if nn != n or tt >= b or tt + d <= a: continue
                for m in ms:
                    peso[m % 12] += min(b, tt + d) - max(a, tt)
                    if nome in ('Contrabaixo', 'Cello', 'Piano E'): grave.append(m)
        if not peso: HARM[n, h] = HARM.get((n, 0)) if h else None; continue
        raiz = min(grave) % 12 if grave else max(peso, key=peso.get)
        pcs = [raiz] + [p for p in sorted(peso, key=peso.get, reverse=True) if p != raiz][:3]
        HARM[n, h] = pcs
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- instrumentos daqui
RNG = np.random.default_rng(5)
def piano(m, dur, vel=1.0):
    f = S.mtof(m); tau = float(np.clip(2.6 * (261 / f) ** 0.6, 0.35, 6)); rel = 0.18
    n = int((min(dur, tau * 2.5) + rel) * S.SR); tt = np.arange(n) / S.SR
    s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 12000: break
        s += (1 / k ** 1.1) * (0.6 + 0.4 * vel) * (np.sin(2 * np.pi * fk * tt) + np.sin(2 * np.pi * fk * 1.0015 * tt)) * np.exp(-tt * k ** 0.6 / tau)
    s += 0.15 * S.lp(RNG.standard_normal(n), 2500) * np.exp(-tt / 0.01)
    env = np.minimum(1, tt / 0.003) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / (rel / 3)))
    return np.tanh(0.6 * s * env) * vel

EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []

# ---------------------------------------------------------------- as partes da partitura, vestidas
for nome, faixa_antes, faixa_depois, pan, g in (('Trompete', 'metais', 'lead', 0.1, 1.0), ('Trompa', 'metais', 'lead2', -0.15, 0.8)):
    for n, tt, d, m in linha(nome):
        s = secao(n); a = T(n, tt); dur = T(n, tt + d) - a; v = g * NIVEL[s]
        if n < 23 or s == 'fim': ev('metais', a, S.nota_metais, m, dur * 0.92, v, pan=pan); continue
        ev(faixa_depois, a, S.nota_lead, m, max(dur * 0.9, 0.08), v, pan=pan)
        if s in DROP: ev('metais', a, S.nota_metais, m, dur * 0.9, 0.45 * v, pan=-pan)
for n, tt, d, m in linha('Trombone'):
    s = secao(n); a = T(n, tt); dur = T(n, tt + d) - a; v = NIVEL[s]
    if n < 23: ev('metais', a, S.nota_metais, m, dur * 0.92, v, pan=-0.3); continue
    ev('rasgo', a, S.nota_guitarra, m, max(dur * 0.9, 0.1), v, False, False)
    ev('metais', a, S.nota_metais, m, dur * 0.9, 0.5 * v, pan=-0.3)
for n, tt, d, m in linha('Tenor'):
    s = secao(n); a = T(n, tt); dur = T(n, tt + d) - a; v = NIVEL[s]
    ev('coro', a, S.nota_coro, m, dur * 0.95, v, pan=-0.1)
    ev('coro', a, S.nota_coro, m + 12, dur * 0.95, 0.55 * v, pan=0.25)
for nome in ('Piano D', 'Piano E'):
    for n, tt, d, m in linha(nome):
        s = secao(n); a = T(n, tt); dur = T(n, tt + d) - a; v = NIVEL[s]
        if s in COM_BUMBO or s == 'entrada':
            ev('pluck', a, S.nota_pluck, m, v * (0.9 if nome == 'Piano D' else 0.6), 0.12 + 0.1 * min(dur, 1), pan=0.3 if nome == 'Piano D' else -0.3)
        else:
            ev('piano', a, piano, m, dur * 1.02, 0.8 * v, pan=(m - 64) / 60)
for nome, pan in (('Violino', 0.35), ('Viola', -0.35), ('Cello', -0.1)):
    for n, tt, d, m in linha(nome):
        s = secao(n); a = T(n, tt); dur = T(n, tt + d) - a; v = NIVEL[s]
        if s in COM_BUMBO and nome == 'Cello': continue
        ev('cordas', a, S.nota_arco, m, dur * 0.95, v * (0.6 if s in COM_BUMBO else 1.0), pan=pan)
        if s in COM_BUMBO and nome != 'Cello':
            ev('stab', a, S.nota_pad, m + (12 if nome == 'Viola' else 0), max(min(dur, 0.6) * 0.85, 0.06), v, 0.004, 0.12, pan=pan)
for n, tt, d, m in linha('Contrabaixo'):
    s = secao(n); a = T(n, tt); dur = T(n, tt + d) - a; v = NIVEL[s]
    if s in COM_BUMBO and d >= 1 - 1e-6:                  # o galope: as 2 colcheias de tercina entre os bumbos
        b = tt
        while b < tt + d - 1e-6:
            for f in (1 / 3, 2 / 3):
                if b + f < tt + d: ev('baixo', T(n, b + f), S.nota_baixo, m, q(n) / 3 * 0.85, v)
            b += 1
    elif s in COM_BUMBO:
        ev('baixo', a, S.nota_baixo, m, min(dur, q(n) / 3) * 0.9, v)
    else:
        ev('sub', a, S.nota_baixo, m, dur * 0.95, v)
for n, tt, d, m in linha('Tímpano'):
    ev('timpano', T(n, tt), S.timpano, m, NIVEL[secao(n)])

# bateria da partitura: caixa (103), tons (100/101 e a pauta dos tons), crash (97), bumbo e pratos
for nome in ('Bateria', 'Tons', 'Bumbo', 'Pratos'):
    for n, tt, d, ms, l, ex in P[nome]:
        if n not in T0: continue
        s = secao(n); a = T(n, tt); v = NIVEL[s]
        for m in ms:
            if nome == 'Bateria':
                if m == 103: ev('caixa', a, S.caixa_pesada, 0.8 * v)
                elif m == 97: ev('pratos', a, S.prato, 0.6 * v)
                else: ev('tons', a, S.tom, 50 if m == 100 else 55, 0.7 * v, pan=0.3)
            elif nome == 'Tons': ev('tons', a, S.tom, 43 + 4 * (round(tt * 3) % 3), 0.7 * v, pan=-0.3 + 0.3 * (round(tt * 3) % 3))
            elif nome == 'Bumbo':
                if s in COM_BUMBO: ev('galope', a, S.bumbo_metal, 0.6 * v)
                else: ev('martelo', a, S.gran_cassa, v)
            else: ev('pratos', a, S.prato, 0.55 * v)

# ---------------------------------------------------------------- a pista por cima
PADRAO = [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1]         # gate em colcheias de tercina (12 por compasso)
GATE_JAN = []
for n in ORDEM:
    s = secao(n); v = NIVEL[s]
    for j in range(4):
        tb = T(n, j)
        if s in COM_BUMBO:
            ev('bumbo', tb, S.bumbo_duro, 1.0 if s in DROP else 0.75); KICKS.append(tb)
            ev('aberto', T(n, j + 2 / 3), S.chimbal, True, 0.5 * v, pan=-0.2)
            if s in DROP: ev('chimbal', T(n, j + 1 / 3), S.chimbal, False, 0.35, pan=0.25)
        elif s in ('entrada', 'build 2', 'volta'):
            ev('bumbof', tb, S.bumbo_duro, 0.5 + 0.5 * (ORDEM.index(n) % 6) / 6)
    for h in (0, 1):
        pcs = HARM.get((n, h))
        if not pcs: continue
        a = T(n, 2 * h); dur = T(n, 2 * h + 2) - a
        vs = [em(pcs[0], 45)] + sorted(em(p, 57) for p in pcs[1:])
        if s in DROP:
            for m in vs + [vs[-1] + 12]: ev('gate', a, S.nota_pad, m, dur * 0.98, 0.8, 0.01, 0.15)
        elif s in ('coro', 'respiro', 'breakdown', 'build 2', 'entrada', 'abertura', 'tema B', 'volta'):
            for m in vs: ev('pad', a, S.nota_pad, m, dur, 0.5 * v, 0.5, 1.0)
    if s in DROP: GATE_JAN.append((T(n, 0), T(n, 4)))
    if n in (37, 85, 123, 187, 235, 273, 312) or (s in DROP and (base(n) - 37) % 8 == 0):
        ev('pratos', T(n, 0), S.prato, 0.8); ev('fx', T(n, 0), S.impacto, 0.9); ev('martelo', T(n, 0), S.gran_cassa, 1.0)
# rufos (caixa em tercinas acelerando) + risers antes de cada drop e da entrada do groove
for alvo, nb in ALVOS:
    i = ORDEM.index(alvo); t_fim = T0[alvo] - (q(alvo) if alvo in SILENCIO_ANTES else 0)
    t_ini = t_fim - nb * q(alvo)
    k = 0.0
    while t_ini + k * q(alvo) < t_fim - 1e-6:
        fr = k / nb; ev('rufo', t_ini + k * q(alvo), S.caixa_pesada, 0.2 + 0.8 * fr ** 1.3)
        k += 1 if fr < 0.25 else 1 / 3 if fr < 0.6 else 1 / 6
    ev('fx', t_ini, S.subida, t_fim - t_ini, 1.0)
# o golpe final em Fá♯ menor
tf = T_FIM
for m in (30, 42, 54, 57, 61, 66, 69, 73, 78): ev('metais', tf, S.nota_metais, m, 3.5, 1.0, pan=(m % 5 - 2) * 0.2)
for m in (54, 57, 61, 66, 69): ev('gate', tf, S.nota_pad, m, 3.5, 0.9, 0.005, 2.5)
for m in (66, 78): ev('lead', tf, S.nota_lead, m, 3.0, 1.0)
ev('coro', tf, S.nota_coro, 61, 3.5, 1.0); ev('coro', tf, S.nota_coro, 66, 3.5, 0.8)
ev('sub', tf, S.nota_baixo, 30, 3.0, 1.0); ev('timpano', tf, S.timpano, 42, 1.0)
ev('martelo', tf, S.gran_cassa, 1.0); ev('bumbo', tf, S.bumbo_duro, 1.0); ev('caixa', tf, S.caixa_pesada, 1.0)
ev('pratos', tf, S.prato, 1.0); ev('fx', tf, S.impacto, 1.0)
DUR = T_FIM + 7.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
FORMA = []
for a, b, s in SECOES:
    ns = [n for n in ORDEM if a <= n <= b]
    if ns: FORMA.append((s, T0[ns[0]], T(ns[-1], 4)))
for s, a, b in FORMA: print(f'  {int(a // 60)}:{a % 60:04.1f}  {s}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- v2: a RAVE
def hoover(m, dur, vel=1.0, sobe=7.0):
    """o hoover de rave: serras desafinadas em largura variável, o pitch subindo no ataque e uma oitava abaixo junto"""
    n = int((dur + 0.25) * S.SR); tt = np.arange(n) / S.SR
    f = S.mtof(m) * 2 ** (-sobe * np.exp(-tt / 0.045) / 12) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * tt) * np.minimum(1, tt / 0.4))
    L = np.zeros(n); R = np.zeros(n)
    for k, o in enumerate((-0.32, -0.18, -0.06, 0.06, 0.18, 0.32)):
        larg = 0.5 + 0.38 * np.sin(2 * np.pi * (0.7 + 0.23 * k) * tt + k)
        x = S.serra(f * 2 ** (o / 12), n) + 0.6 * S.quadrada(f * 2 ** (o / 12), n, float(np.mean(larg)))
        x += 0.7 * S.serra(f / 2 * 2 ** (-o / 12), n)
        if k % 2: L += x
        else: R += x
    x = np.stack([L, R], 1) / 6
    x = S.lp(x, 3800)
    env = S.adsr(n, 0.008, 0.25, 0.85, 0.12, dur)
    return np.tanh(1.8 * x * env[:, None]) * vel
def stab(pcs, vel=1.0, dur=0.16):
    """rave stab: acorde de órgão + serra, curto e seco (a 'pedrada')"""
    n = int((dur + 0.12) * S.SR); tt = np.arange(n) / S.SR; x = np.zeros(n)
    for m in pcs:
        f = S.mtof(m)
        x += S.serra(f * 1.003, n) + S.serra(f * 0.997, n) + 0.8 * S.quadrada(f * 2, n) + 0.5 * S.seno(f / 2, n)
    x = S.lp(x / len(pcs), 5000)
    env = np.minimum(1, tt / 0.002) * np.where(tt < dur, np.exp(-tt / 0.18), np.exp(-dur / 0.18) * np.exp(-(tt - dur) / 0.03))
    return np.tanh(1.5 * x * env) * vel
def sirene(seg, m0=54, vel=1.0):
    """hoover subindo uma oitava e meia: a sirene antes do drop"""
    n = int(seg * S.SR); tt = np.arange(n) / S.SR; fr = tt / seg
    f = S.mtof(m0 + 18 * fr ** 1.6)
    x = sum(S.serra(f * 2 ** (o / 12), n) for o in (-0.3, -0.1, 0.1, 0.3)) / 4 + 0.6 * S.serra(f / 2, n)
    return np.tanh(1.5 * S.lp_var(x[:, None], 2500 + 5000 * fr, q=1.5)[:, 0]) * np.minimum(1, fr * 3) ** 2 * vel
def bumbo_rave(vel=1.0):
    """bumbo de hard trance de rave: mais estalo, mais drive e uma cauda que zumbe"""
    n = int(0.42 * S.SR); tt = np.arange(n) / S.SR
    f = 48 + 260 * np.exp(-tt / 0.016)
    x = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.exp(-tt / 0.2)
    x += 0.7 * S.hp(RNG.standard_normal(n), 3000) * np.exp(-tt / 0.004)
    return np.tanh(5.0 * x) / np.tanh(5.0) * vel

RAVE = DROP | {'golpes'}
ACID = {'groove': (500, 900), 'tema B': (500, 800), 'build 1': (500, 3000), 'ponte': (500, 900), 'build final': (700, 3500), 'entrada': (300, 700)}
ACID_PAD = [0, 12, 0, 0, 12, 0, 7, 0, 12, 0, 12, 0]
ACID_AC = {0, 4, 8, 10}
for n, tt, d, m in linha('Trompete'):
    s = secao(n)
    if s in DROP:
        a = T(n, tt); dur = T(n, tt + d) - a
        ev('hoover', a, hoover, m - 12, max(dur * 0.9, 0.1), 1.0, 7.0 if d >= 0.6 else 2.0)
for n, tt, d, m in linha('Trompa'):
    if n < 23 and d >= 0.6: ev('ravestab', T(n, tt), stab, [m, m + 3, m + 7, m + 12], 0.9, 0.3)
iacid = {}
for n in ORDEM:
    s = secao(n)
    if s in DROP:
        for h in (0, 1):
            pcs = HARM.get((n, h))
            if not pcs: continue
            ac = [em(pcs[0], 57)] + sorted(em(p, 60) for p in pcs[1:3])
            for b in ((0, 1.0), (2 / 3 + 1, 0.8)):
                ev('ravestab', T(n, 2 * h + b[0]), stab, ac + [ac[0] + 12], b[1])
        for j in (1, 3): ev('palmas', T(n, j), S.palma, 1.0)
    if s in ACID:
        lo, hi = ACID[s]; ns = [k for k in ORDEM if rotulo(k) == rotulo(n)]; fr0 = ns.index(n) / len(ns)
        for k in range(12):
            pcs = HARM.get((n, k // 6))
            if not pcs: continue
            fr = fr0 + k / 12 / len(ns)
            ev('acid', T(n, k / 3), S.nota_acid, em(pcs[0], 33) + ACID_PAD[k], BARRA / 12 * 0.7, 1.0 if k in ACID_AC else 0.75,
               k in ACID_AC, lo * (hi / lo) ** fr)
for alvo, nb in ALVOS[1:]:
    if alvo == 179: continue
    t_fim = T0[alvo] - (q(alvo) if alvo in SILENCIO_ANTES else 0)
    ev('sirene', t_fim - 8 * q(alvo), sirene, 8 * q(alvo), 50, 1.0)
EV['bumbo'] = [(t0, bumbo_rave, args, pan, g) for t0, fn, args, pan, g in EV['bumbo']]
ev('ravestab', T_FIM, stab, [54, 57, 61, 66, 69], 1.0, 1.2)

# ---------------------------------------------------------------- v3: a voz da original
import soundfile as sf
VOZ = {}
for nome in ('voz-original', 'voz-8vb'):
    x, sr = sf.read(AQUI / f'dados/{nome}.wav', dtype='float32'); assert sr == S.SR; VOZ[nome] = x
TRECHOS = []          # (t0 nosso, t0 gravação, duração): compassos seguidos sem silêncio no meio
for n in ORDEM:
    if TRECHOS and n not in SILENCIO_ANTES and abs(TRECHOS[-1][0] + TRECHOS[-1][2] - T0[n]) < 1e-6:
        a, r, d = TRECHOS[-1]; TRECHOS[-1] = (a, r, d + 4 * q(n))
    else: TRECHOS.append((T0[n], REC(n), 4 * q(n)))
def voz(nome):
    x = VOZ.pop(nome); out = np.zeros((int((T_FIM + 8) * S.SR) + S.SR, 2), dtype=np.float32); f = 256
    for a, r, d in TRECHOS:
        i, j, k = int(a * S.SR), int(r * S.SR), int(d * S.SR)
        seg = x[j:j + k].copy(); k = len(seg)
        seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
        out[i:i + k] += seg
    return out

# ---------------------------------------------------------------- render e mix (uma faixa por vez)
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA) / S.SR
GATE = np.ones(NA, dtype=np.float32)
for a, b in GATE_JAN:
    i0, i1 = int(a * S.SR), int(b * S.SR); x = (TT[i0:i1] - a) / (BARRA / 12)
    GATE[i0:i1] = np.array(PADRAO, dtype=np.float32)[x.astype(int) % 12] * ((x % 1) < 0.8)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(np.float32)
MUDO = np.ones(NA, dtype=np.float32)
for a, b in SIL:
    i0, i1 = int(a * S.SR), int(b * S.SR); MUDO[i0:i0 + 300] = np.linspace(1, 0, 300); MUDO[i0 + 300:i1] = 0
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
pts = [(0, 900)]
for alvo, nb in ALVOS:
    t_fim = T0[alvo]; pts += [(t_fim - nb * q(alvo) - 0.01, 1500), (t_fim - 0.02, 10000), (t_fim, 6000)]
for a, b, s in SECOES:
    ns = [n for n in ORDEM if a <= n <= b]
    if ns and s.replace(' ²', '') in ('breakdown', 'respiro', 'coro', 'volta'): pts += [(T0[ns[0]] + 0.05, 1200)]
pts += [(DUR, 6000)]
C_PLUCK = curva(pts)
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []): S.somar(x, np.asarray(fn(*args), dtype=np.float32), t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def sc(x, prof, solta=0.12): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db)); x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
B3 = BARRA / 4
entra(sc(S.delay_pingpong(S.lp_var(S.hp(render('pluck'), 180), C_PLUCK, q=1.3), B3 * 2 / 3, 0.3, corte=4000), 0.5), -21, 0.3)
entra(sc(S.hp(render('gate'), 140), 0.35) * GATE[:, None], -19, 0.35)
entra(sc(render('pad'), 0.5), -23, 0.6)
entra(sc(S.hp(render('stab'), 200), 0.4), -22, 0.25)
entra(render('cordas'), -22, 0.5)
entra(S.hp(S.formante_aah(render('coro')), 120), -19, 0.8)
entra(sc(S.delay_pingpong(S.hp(render('lead'), 250), B3 * 2 / 3, 0.25, corte=4500), 0.35), -16, 0.4)
entra(sc(S.hp(render('lead2'), 200), 0.35), -20, 0.4)
entra(render('metais'), -20, 0.45)
entra(sc(S.hp(render('hoover'), 90), 0.4), -17, 0.35)
entra(sc(S.hp(render('ravestab'), 150), 0.3, 0.08), -17, 0.3)
entra(sc(S.hp(render('acid'), 60), 0.5), -20, 0.12)
entra(render('palmas'), -21, 0.3)
entra(S.hp(render('sirene'), 200), -22, 0.4)
print('voz…', flush=True)
v = voz('voz-original'); v8 = voz('voz-8vb')
v = S.hp(v, 90); v8 = S.lp(S.hp(v8, 45), 2500)
vv = (v + 0.55 * v8).astype(np.float32)[:NA]
if len(vv) < NA: vv = np.pad(vv, ((0, NA - len(vv)), (0, 0)))
vv = np.tanh(1.4 * vv / (np.abs(vv).max() + 1e-9)) * 0.8
entra(sc(vv, 0.15), -14.5, 0.55); del v, v8, vv
x = render('rasgo'); entra(sc(S.lp(S.distorcao(x, 18, 3500, 110), 6000), 0.4), -20, 0.15); del x
entra(render('piano'), -20, 0.55)
x = render('baixo'); entra(sc(0.7 * S.lp(x, 220) + 0.4 * S.distorcao(x, 8, 2400, 70), 0.6, 0.1), -17); del x
entra(S.lp(render('sub'), 220), -21)
x = render('bumbo'); entra(np.tanh(1.3 * x), -13.5); del x
entra(S.lp(render('bumbof'), 300), -19)
entra(render('galope'), -24)
entra(render('caixa'), -19, 0.25)
entra(render('rufo'), -21, 0.2)
entra(render('tons'), -21, 0.3)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(render('pratos'), -24, 0.2)
entra(render('martelo'), -18, 0.35)
entra(render('timpano'), -20, 0.4)
entra(S.lp(render('fx'), 9000), -23, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=3.5, escuro=6500, pre=0.03) * MUDO[:, None], -20); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for s, a, b in FORMA: print(f'  {s:14s} {db(a + 0.02, b - 0.02):6.1f} dB')
for a, b in SIL: print(f'  silêncio       {db(a + 0.02, b - 0.02):6.1f} dB')
