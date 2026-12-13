"""Aqualung (Jethro Tull, 1971) como TRANCE DE ROCK PROGRESSIVO, com a gravação inteira e na ordem (voz do Ian Anderson,
guitarra do Martin Barre), nada esticado. Só a subida e os dois drops são novos, abertos em dois cortes da gravação.
Velocidades: onde a banda toca, a pista segue a grade dela (dados/batidas.json, amarrada à partitura): partes lentas a
~61 com o bumbo em dobro (~122); partes rápidas a ~181 (drum and bass). Os drops andam a 3/4 do solo (181,6 → 136,2):
MODULAÇÃO MÉTRICA: nos 4 últimos compassos do solo o bumbo já marca 3 batidas a cada 4, e o drop só continua; no fim do
drop 1 um tique faz o caminho inverso (4 a cada 3).
Harmonia: partitura do Andy Aledort, com o violão 3 semitons acima do escrito (capotraste; conferido no som).
Drop A = a progressão do refrão (Sol m | Réb | Mib | Fá | Solb Réb | Mib Réb | Si Ré | Sol m) com o riff na guitarra;
drop B = a do solo (Sol m | Mib | Fá | Sol m) com um tema que nasce do riff.    Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, tempfile, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S, pista as PI
SR = S.SR; F32 = np.float32; RNG = np.random.default_rng(1971); em = PI.em

# ---------------------------------------------------------------- harmonia (por semínima da gravação)
N = {n: i for i, n in enumerate('C Db D Eb E F Gb G Ab A Bb B'.split())}
def ac(n): r = N[n.rstrip('m')]; return r, [r, (r + (3 if n.endswith('m') else 4)) % 12, (r + 7) % 12]
def seq(txt, rep=1): return [ac(x) for x in txt.split() for _ in range(rep)]
CH = seq('Gm Gm Db Db Eb Eb F F Gb Db Eb Db B D')
V8 = 'Gm F F C Cm Gm F F'; VL = seq(V8, 2)
HARM = seq('Gm', 8) + CH * 4 + (VL * 2 + seq('F', 4)) * 2 \
    + seq('Gm F F Gm Gm F F Gm Gm F F Gm Cm Cm F F F F ' + f'{V8} {V8} F F ' * 2, 4) \
    + seq('Gm Gm F F F F C C Cm Cm Gm Gm F F F F', 4) \
    + seq('Gm Eb F Gm Gm Eb F Gm Gm Eb F Gm Gm Eb F F F F ' + 'Gm Eb F Gm ' * 3 + 'Gm Eb F F F F', 4) \
    + VL * 2 + seq('F', 4) + seq('Gm', 8) + CH * 4 + seq('Gm', 18)
FRASE_A = seq('Gm Gm Db Db Eb Eb F F Gb Db Eb Db B D Gm Gm', 2); FRASE_B = seq('Gm Eb F Gm Gm Eb F D', 4)

# ---------------------------------------------------------------- a linha do tempo, em pulsos da pista
J = json.load(open(DADOS / 'batidas.json')); Q = np.array(J['lisa']); NQ = J['fim']; assert len(HARM) == NQ, (len(HARM), NQ)
DUR_G = 399.0                                                        # daqui em diante a gravação é só silêncio
def tq(q): return float(np.interp(q, np.arange(len(Q)), Q)) if q <= len(Q) - 1 else float(Q[-1] + (q - len(Q) + 1) * (Q[-1] - Q[-2]))
PS = float(Q[J['partes']['verso3']] - Q[J['partes']['solo'] + 72]) / 72; PD = PS * 4 / 3; BPM = 60 / PD   # o pulso do drop
FORMA = [('riff', 0, 8, 1), ('verso_p', 8, 64, 2), ('praca', 64, 136, 2), ('subida', 32), ('drop1', 128), ('rapidos', 136, 352, 1),
         ('respiro', 352, 416, 1), ('solo', 416, 560, 1), ('drop2', 128), ('mansa', 560, 596, 2), ('riff2', 596, 604, 1),
         ('volta', 604, 660, 2), ('final', 660, 678, 1)]
PRE = 0.03; TB = [PRE]; SEC = []; QS = []; HP = []; LIM = {}; CORTES = []
for nome, *f in FORMA:
    k0 = len(SEC)
    if len(f) == 3:
        a, z, div = f
        if nome in ('riff', 'rapidos', 'mansa'): CORTES.append([a, z, TB[-1]])
        else: CORTES[-1][1] = z
        for q in range(a, z):
            for d in range(div): SEC.append(nome); QS.append(q + d / div); HP.append(HARM[q]); TB.append(TB[-1] + tq(q + (d + 1) / div) - tq(q + d / div))
    else:
        for i in range(f[0]):
            p = 60 / (122 + (BPM - 122) * i / 31) if nome == 'subida' else PD
            SEC.append(nome); QS.append(None); HP.append(ac('Gm' if i < 16 else 'Eb' if i < 20 else 'F' if i < 24 else 'D') if nome == 'subida' else (FRASE_A * 2 + FRASE_B * 2)[i]); TB.append(TB[-1] + p)
    LIM[nome] = (k0, len(SEC))
TB = np.array(TB); KF = len(SEC)
def tb(k): return float(np.interp(k, np.arange(len(TB)), TB))
def K(n, p=0): return LIM[n][p]
OFF_FIM = CORTES[-1][2] - tq(CORTES[-1][0])                           # tempo da faixa = tempo da gravação + OFF_FIM no último trecho
DUR = DUR_G + OFF_FIM + 3.0
def tg(s): return s + OFF_FIM
SIL = (tb(K('subida', 1) - 4), tb(K('subida', 1)))                    # um compasso de silêncio: só o "Hey, Aqualung"
SOZINHO = (tb(K('solo', 1) - 4), tb(K('solo', 1)))                    # o último compasso do solo: só a guitarra dele

# ---------------------------------------------------------------- picotes da gravação (nunca esticados)
VOZ, _ = sf.read(str(DADOS / 'vocals.wav'), dtype='float32'); GUI, _ = sf.read(str(DADOS / 'other.wav'), dtype='float32', stop=int(14 * SR))
def corte(src, a, z, vel=1.0, ent=0.004, solta=0.03):
    y = src[int(a * SR):int(z * SR)].copy(); e = max(2, int(ent * SR)); s = int(solta * SR)
    y[:e] *= np.linspace(0, 1, e, dtype=F32)[:, None]; y[-s:] *= np.linspace(1, 0, s, dtype=F32)[:, None]; return y * F32(vel)
HEY = (63.28, 65.02); HEY2 = (360.42, 362.0); AQUA = (64.34, 65.0)
RIFF_T = [5.015, 5.265, 5.515, 5.765, 6.0, 6.47, 6.80]; RIFF_P = [0, .5, 1, 1.5, 2, 3]; RIFF_D = [.46, .46, .46, .46, .7, .5]
RIFF_M = [50, 43, 46, 48, 49, 48]                                     # ré sol sib dó dó# dó

# ---------------------------------------------------------------- eventos
EV = defaultdict(list); KICKS = []; GATE_JAN = []
def ev(f, t, fn, *a, pan=0.0, g=1.0): EV[f].append((t, fn, a, pan, g))
def kick(t, v=1.0, f='bumbo'): ev(f, t, S.bumbo_duro if f == 'bumbod' else S.bumbo, v); KICKS.append(t)
def rola(t, dt, b, v=0.95):
    for q in (1, 2, 3): ev('baixo', t + q * dt / 4, S.nota_baixo, em(b, 33), dt / 4 * 0.8, v)
def pad(t, d, b, cls, v=0.7, at=0.4):
    ev('pad', t, S.nota_pad, em(b, 43), d, 0.55 * v / .7, at, 1.3)
    for m in sorted(em(p, 57) for p in cls): ev('pad', t, S.nota_pad, m, d, v, at, 1.4)
def muda(k): return k in INI or HP[k] != HP[k - 1]
INI = {a for a, _ in LIM.values()}
def ate(k):
    """quanto dura o acorde que começa em k"""
    z = k + 1
    while z < KF and SEC[z] == SEC[k] and HP[z] == HP[k]: z += 1
    return tb(z) - tb(k)
def riff(k, dobra=(12,), real=True, v=1.0):
    """o riff num compasso do drop: guitarra sintetizada + a do Martin Barre, nota por nota + leads em outras oitavas"""
    for i, (p, d, m) in enumerate(zip(RIFF_P, RIFF_D, RIFF_M)):
        t = tb(k + p); ev('guitarra', t, S.nota_guitarra, m, d * PD, v)
        for o in dobra: ev('lead', t, S.nota_lead, m + o, d * PD * 0.95, v * (1.0 if o == 12 else 0.55))
        if real: ev('barre', t - 0.004, corte, GUI, RIFF_T[i], min(RIFF_T[i + 1], RIFF_T[i] + (RIFF_P[i + 1] - p if i < 5 else 1) * PD), v)
def gallop(t, dt, b, v=0.9):
    for q, d in ((0, .42), (.5, .2), (.75, .2)): ev('reese', t + q * dt, PI.reese, em(b, 31), d * dt, v if q == 0 else v * .8)
def dnb(k, i, cheio):
    """um tempo de drum and bass (a gravação já está em 181)"""
    t = tb(k); dt = tb(k + 1) - t; j = i % 4
    if j == 0: kick(t, 1.0, 'bumbod')
    if j == 2: kick(t + dt / 2, 0.9, 'bumbod')
    if cheio and j == 0 and i % 8 == 4: kick(t + dt * .75, 0.5)
    if j in (1, 3): ev('caixa', t, S.caixa, 1.0); ev('caixa_seca', t, PI.caixa_seca, 0.85)
    if cheio and i % 8 in (2, 7): ev('caixa_seca', t + dt * (.25 if i % 8 == 2 else .75), PI.caixa_seca, 0.2)
    ev('chimbal', t, S.chimbal, False, 0.4, pan=.25); ev('chimbal', t + dt / 2, S.chimbal, False, 0.5 if cheio else 0.3, pan=.25)
    if cheio: ev('shaker', t + dt / 4, PI.shaker, 0.25, pan=-.3); ev('shaker', t + 3 * dt / 4, PI.shaker, 0.3, pan=-.3)

for k in range(KF):
    n = SEC[k]; a, z = LIM[n]; i = k - a; fr = i / max(1, z - a - 1); t = tb(k); dt = tb(k + 1) - t; b, cls = HP[k]; j = i % 4
    if SIL[0] - 1e-6 <= t < SIL[1] - 1e-6 or SOZINHO[0] - 1e-6 <= t < SOZINHO[1] - 1e-6: continue
    if n == 'verso_p' or n == 'volta':                               # 4 frases de 28 pulsos: 4 de riff + 24
        f, p = divmod(i, 28); forte = n == 'volta'; nivel = f + (2 if forte else 0)
        if p < 4:                                                    # o riff respira: só o chimbal e, na volta, o bumbo
            if nivel >= 3: kick(t, 0.9, 'bumbod')
            elif f: ev('chimbal', t + dt / 2, S.chimbal, False, 0.35, pan=.25)
            if nivel >= 2 and p == 0:
                for q, d, m in zip(RIFF_P, RIFF_D, RIFF_M): ev('leadv', tb(k + q), S.nota_lead, m + 12, d * dt, 0.8)
        else:
            if nivel >= 1 or i % 2 == 0: kick(t, 0.85 + .15 * (nivel >= 3), 'bumbod' if nivel >= 3 else 'bumbo')
            if nivel >= 1: ev('aberto', t + dt / 2, S.chimbal, True, 0.35 + .06 * min(nivel, 4), pan=-.15)
            if nivel >= 2 and p % 2: ev('palma', t, S.palma, 0.8)
            if nivel >= 1: rola(t, dt, b, 0.8 + .05 * min(nivel, 4))
            elif muda(k): ev('sub', t, PI.sub, em(b, 28), ate(k) * .95, 0.8)
            if nivel >= 3:
                for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.3 + .25 * (q == 2), pan=.25)
            if nivel >= 4 and muda(k):
                for m in sorted(em(x, 57) for x in cls): ev('gate', t, S.nota_pad, m, ate(k) * .98, 0.8, 0.01, 0.15)
                for q, m in enumerate(sorted(em(x, 64) for x in cls)): ev('coro', t, S.nota_coro, m, ate(k) * .95, 0.4, pan=(q - 1) * .5)
        if p == 0 and (f or forte): ev('pratos', t, S.prato, 0.6); ev('fx', t, S.impacto, 0.5 if not forte else 0.8)
    elif n in ('praca', 'mansa'):
        meio = n == 'praca' and i >= 72
        if muda(k): pad(t, ate(k), b, cls, 0.6, 0.7); ev('sub', t, PI.sub, em(b, 28), ate(k) * .95, 0.5 if not meio else 0.7)
        if meio and i % 2 == 0: kick(t, 0.35 + 0.4 * (i - 72) / 72, 'bumbof')
        if meio and i >= 108: ev('chimbal', t + dt / 2, S.chimbal, False, 0.25, pan=.3)
        if meio and j % 2 == 0: ev('arp', t + dt / 2, S.nota_pluck, sorted(em(x, 74) for x in cls)[(i // 2) % 3], 0.45, 0.35, pan=.4 if j else -.4)
    elif n == 'subida':
        if i < 16 or j % 2 == 0 or i >= 24: kick(t, 0.5 + 0.5 * fr, 'bumbof' if i < 8 else 'bumbo')
        if i >= 24: kick(t + dt / 2, 0.8)
        ev('aberto', t + dt / 2, S.chimbal, True, 0.25 + .3 * fr, pan=-.15)
        if muda(k): pad(t, ate(k) if i < 24 else tb(a + 28) - t, b, cls, 0.7, 0.2)
        for q in range(4):                                           # o riff da gravação picotado em semicolcheias, cada vez mais curto
            idx = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 5, 5, 4, 3, 2][(j * 4 + q) % 16] if i < 24 else [4, 4, 5, 5][q]
            if i >= 8 or q % 2 == 0: ev('picote', t + q * dt / 4, corte, GUI, RIFF_T[idx], RIFF_T[idx] + dt / 4 * (.9 if i < 24 else .6), 0.6 + .4 * fr, 0.003, 0.012)
        seqa = sorted(em(x, 62) for x in cls)
        for q in range(4): ev('arp', t + q * dt / 4, S.nota_pluck, (seqa + [seqa[0] + 12])[q], 0.5, 0.12, pan=.35 * (1 if q % 2 else -1))
    elif n in ('drop1', 'drop2'):
        d2 = n == 'drop2'; B_ = i >= 64; p = i % 32
        kick(t, 1.0, 'bumbod'); ev('aberto', t + dt / 2, S.chimbal, True, 0.6, pan=-.15)
        if j % 2: ev('palma', t, S.palma, 1.0)
        for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + .3 * (q == 2), pan=.25)
        if d2 or B_: ev('ride', t, PI.ride, 0.5 + .2 * (j == 0), pan=.35)
        if p == 0: ev('pratos', t, S.prato, 0.9); ev('grancassa', t, S.gran_cassa, 1.0)
        rola(t, dt, b, 1.0)
        ter = (cls[1] - b) % 12; linha = [0, 12, 0, 7, 0, 12, ter, 0, 0, 12, 7, 0, 12, 0, ter, 7]
        for q in range(4):
            nn = linha[(j * 4 + q) % 16]; ev('acid', t + q * dt / 4, S.nota_acid, em(b, 45) + nn, dt / 4 * .85, 0.8, nn == 12 or q == 0, 700 + 2000 * fr)
        if muda(k):
            for m in sorted(em(x, 57) for x in cls): ev('gate', t, S.nota_pad, m, ate(k) * .99, 0.85, 0.01, 0.15)
            GATE_JAN.append((t, t + ate(k), max(1, round(ate(k) / PD))))
            if d2 or B_:
                for q, m in enumerate(sorted(em(x, 64) for x in cls)): ev('coro', t, S.nota_coro, m, ate(k) * .95, 0.5, pan=(q - 1) * .5)
        if not B_:
            if p in (0, 28): riff(k, (12, 24, 0) if d2 else (12,))
            elif p < 28 and muda(k):                                 # os acordes do refrão em golpes de guitarra
                L = round(ate(k) / PD)
                for q, d in ((0, 1.3), (1.5, .4), (2.5, .9)) if L >= 4 else ((0, .9), (1.5, .4)): ev('guitarra', tb(k + q), S.nota_guitarra, em(b, 37), d * PD, 0.85)
        elif muda(k) : ev('guitarra', t, S.nota_guitarra, em(b, 37), min(ate(k), 4 * PD) * .9, 0.6)

# ---- os temas dos drops: (pulso, duração, nota) em 8 compassos
TEMA_A = [(4, 1.5, 65), (5.5, .5, 63), (6, 2, 61), (8, 1.5, 63), (9.5, .5, 65), (10, 2, 67), (12, 1.5, 69), (13.5, .5, 67), (14, 2, 65),
          (16, 1.5, 66), (17.5, .5, 65), (18, 2, 61), (20, 1.5, 63), (21.5, .5, 65), (22, 2, 61), (24, 2, 63), (26, 2, 62)]
TEMA_B = [(0, .5, 74), (.5, .5, 67), (1, .5, 70), (1.5, .5, 72), (2, 1, 73), (3, 1, 72), (4, 1.5, 70), (5.5, .5, 67), (6, 1, 70), (7, 1, 72),
          (8, 1.5, 69), (9.5, .5, 65), (10, 1, 69), (11, 1, 72), (12, 1.5, 70), (13.5, .5, 69), (14, 2, 67),
          (16, .5, 74), (16.5, .5, 67), (17, .5, 70), (17.5, .5, 72), (18, 1, 73), (19, 1, 72), (20, 1.5, 70), (21.5, .5, 72), (22, 1, 74), (23, 1, 75),
          (24, 1.5, 77), (25.5, .5, 75), (26, 1, 74), (27, 1, 72), (28, 3.5, 74)]
def tema(notas, k0, transp=0, v=1.0):
    for p, d, m in notas: ev('lead', tb(k0 + p), S.nota_lead, m + transp, d * PD * .93, v)
D1, D2 = K('drop1'), K('drop2')
tema(TEMA_A, D1 + 32, 0, .8)
for k0 in (D2, D2 + 32): tema(TEMA_A, k0, 0, .85); tema(TEMA_A, k0, 12, .4)
for k0 in (D1 + 64, D1 + 96): tema(TEMA_B, k0); tema(TEMA_B, k0, -12, .5)
for k0 in (D2 + 64, D2 + 96): tema(TEMA_B, k0); tema(TEMA_B, k0, -12, .55); tema(TEMA_B, k0, 12, .4)
for k0 in (D1 + 64, D1 + 80, D1 + 96, D1 + 112, D2 + 64, D2 + 80, D2 + 96, D2 + 112): riff(k0, ())    # a guitarra de verdade abre cada frase
# ---- a voz nos drops: o grito no silêncio e os picotes
ev('grito', SIL[0] + 0.05, corte, VOZ, *HEY, 1.0, 0.02, 0.06)
ev('chop', tb(D1 + 60), corte, VOZ, *HEY2, 0.9, 0.02, 0.06)
for k0 in (D2 + 16, D2 + 48): ev('chop', tb(k0), corte, VOZ, *HEY, 1.0, 0.02, 0.06)
for k0 in (D2 + 64, D2 + 80, D2 + 96, D2 + 112):
    for p, o, l in ((4, 0, .2), (4.5, 0, .2), (5, 0, .2), (5.5, .0, .64)): ev('chop', tb(k0 + p), corte, VOZ, AQUA[0] + o, AQUA[0] + o + l, 0.9, 0.006, 0.02)
for i in range(12): ev('chop', tb(D2 + 124 + i / 4) , corte, VOZ, 63.33, 63.33 + .1, .5 + .04 * i, .004, .015)        # "Hey" em metralhadora, e o vazio

# ---- versos rápidos, respiro e solo
a, z = LIM['rapidos']
for k in range(a, z):
    i = k - a; b, cls = HP[k]; cheio = i >= 72; dnb(k, i, cheio)
    if muda(k) or i % 8 == 0:
        d = min(ate(k), tb(k + 8 - i % 8) - tb(k)); ev('reese', tb(k), PI.reese, em(b, 31), d * .6, 0.95); ev('reese', tb(k) + d * .75, PI.reese, em(b, 31), d * .2, 0.8)
    if muda(k) and cheio: pad(tb(k), ate(k), b, cls, 0.6, 0.15)
    if cheio and i % 4 in (0, 2, 3): ev('arp', tb(k) + (.5 * (i % 4 == 2)) * PS, S.nota_pluck, sorted(em(x, 67) for x in cls)[i % 3], 0.5, 0.2, pan=.3)
    if i in (0, 72, 144): ev('pratos', tb(k), S.prato, 0.8); ev('fx', tb(k), S.impacto, 0.8)
a, z = LIM['respiro']
for k in range(a, z):
    i = k - a; b, cls = HP[k]
    if muda(k): pad(tb(k), ate(k), b, cls, 0.7, 0.5); ev('sub', tb(k), PI.sub, em(b, 28), ate(k) * .95, 0.7)
    if i % 4 == 0: kick(tb(k), 0.5 + .4 * i / 64, 'bumbof')
    if i >= 48: kick(tb(k), 0.6 + .3 * (i - 48) / 16)
a, z = LIM['solo']
for k in range(a, z - 4):
    i = k - a; b, cls = HP[k]; t = tb(k)
    virada = i >= 124                                                # daqui ao fim o bumbo conta em 3 sobre 4
    if not virada: dnb(k, i, True); gallop(t, PS, b)
    if i >= 72 and not virada and i % 2 == 0: kick(t, 0.8)
    if muda(k):
        pad(t, min(ate(k), SOZINHO[0] - t), b, cls, 0.6, 0.1)
        if i >= 72: [ev('coro', t, S.nota_coro, m, min(ate(k), SOZINHO[0] - t) * .95, 0.4, pan=(q - 1) * .5) for q, m in enumerate(sorted(em(x, 64) for x in cls))]
    if i in (0, 72): ev('pratos', t, S.prato, 0.9); ev('fx', t, S.impacto, 0.9)
t0 = tb(K('solo') + 124); t1 = SOZINHO[0]
for i in range(12):                                                  # 16 semínimas = 12 pulsos do drop
    t = t0 + (t1 - t0) * i / 12; kick(t, 1.0, 'bumbod'); ev('aberto', t + PD / 2, S.chimbal, True, 0.55, pan=-.15); rola(t, (t1 - t0) / 12, N['F'], 1.0)
    if i % 2: ev('palma', t, S.palma, .9)
def rufo(t0, t1, v=1.0, n=48):
    for i in range(n): fr = i / n; ev('rufo', t0 + (t1 - t0) * fr ** .8, S.caixa, v * (.15 + .85 * fr ** 1.4))
rufo(tb(K('subida') + 12), SIL[0]); ev('fx', tb(K('subida')), S.subida, SIL[0] - tb(K('subida')), .9)
rufo(t0, t1, .9, 40); ev('fx', t0 - 2, S.subida, t1 - t0 + 2, .9)
for i in range(16): ev('aro', tb(D1 + 116 + i * .75), PI.aro, .5 + .03 * i, pan=.3 if i % 2 else -.3)      # 4 sobre 3: anuncia o 181
for i in range(16): ev('rufo', tb(D1 + 124 + i / 4), S.caixa, .3 + .045 * i)
for n, v in (('drop1', 1.0), ('drop2', 1.0), ('praca', .5), ('mansa', .7), ('riff2', .6)): ev('fx', tb(K(n)), S.impacto, v)
for n in ('drop1', 'drop2'): ev('fx', tb(K(n) + 64), S.impacto, .9)
# ---- os últimos acordes da gravação (Réb, Mib, Fá … Fá): a pista só reforça
for s, r, d in ((387.53, 'Db', 1.9), (389.56, 'Eb', 2.1), (391.82, 'F', 2.1), (394.07, 'F', 2.6)):
    t = tg(s); b, cls = ac(r); ev('grancassa', t, S.gran_cassa, 1.0); ev('pratos', t, S.prato, .8); ev('sub', t, PI.sub, em(b, 28), d, .9)
    for q, m in enumerate(sorted(em(x, 64) for x in cls)): ev('coro', t, S.nota_coro, m, d, .5, pan=(q - 1) * .5)
    pad(t, d, b, cls, .7, .02)
KICKS.sort()

mmss = lambda t: f'{int(t // 60)}:{int(t % 60):02d}'
CAPS = dict(riff='O riff', verso_p='O homem no banco da praça', praca='Praça vazia', subida='Subida', drop1='Drop 1', rapidos='A banda dispara (drum and bass)',
            respiro='Respiro', solo='O solo do Martin Barre', drop2='Drop 2: três quartos', mansa='Sozinho de novo', riff2='O riff volta', volta='A pista inteira', final='O último acorde')
(AQUI / 'descricao-youtube.txt').write_text('Aqualung (trance de rock progressivo)\n\n' + """A Aqualung inteira, na ordem, com a voz do Ian Anderson e a guitarra do Martin Barre no tempo original: nada foi
esticado. As partes lentas viram trance com o bumbo em dobro, as rápidas viram drum and bass, e os dois drops andam a
exatos três quartos da velocidade do solo (modulação métrica, truque de rock progressivo).\n\n""" + '\n'.join(f'{mmss(tb(K(n)))} {c}' for n, c in CAPS.items()) +
    '\n\nMúsica: "Aqualung" (Ian Anderson / Jennie Anderson), Jethro Tull, álbum Aqualung, 1971 (gravação original).\n')
print(f'{DUR:.0f} s ({DUR/60:.2f} min); drops a {BPM:.1f} bpm')
for n, (a, z) in LIM.items(): print(f'  {mmss(tb(a))} {n:8s} pulsos {a}–{z}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)
if sys.argv[1] == '--descricao': sys.exit()

# ---------------------------------------------------------------- render (mix e envio no disco: a máquina tem 7 GB)
NA = int(DUR * SR) + SR; TT = (np.arange(NA) / SR).astype(F32); TMP = tempfile.TemporaryDirectory(dir=DADOS)
def disco(n): return np.memmap(f'{TMP.name}/{n}', F32, 'w+', shape=(NA, 2))
mix = disco('mix'); envio = disco('envio')
def rampa(d):
    p = [(0, d['riff'][0])]
    for n, (a, z) in LIM.items(): p += [(tb(a) + .01, d[n][0]), ((tb(z) if n != 'final' else DUR) - .01, d[n][-1])]
    return np.interp(TT, *zip(*p)).astype(F32)
def curva(p): xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(F32)
def por_canal(fn, x): return np.stack([np.asarray(fn(x[:, c:c + 1]), F32)[:, 0] for c in range(2)], 1)    # um canal por vez: metade da memória
CALA = np.ones(NA, F32)
for a, z in (SIL, SOZINHO): i0, i1 = int(a * SR), int(z * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
GATE = np.ones(NA, F32); PADR = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], F32)
for a, z, L in GATE_JAN: i0, i1 = int(a * SR), int(z * SR); x = (TT[i0:i1] - a) / PD * 4; GATE[i0:i1] = PADR[np.clip(x, 0, None).astype(int) % 16] * ((x % 1) < .78)
GATE = np.clip(S.lp(GATE, 250), 0, 1).astype(F32)
def render(nome):
    x = np.zeros((NA, 2), F32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        y = np.asarray(fn(*args), F32); i = int(t0 * SR)
        if y.ndim == 2: k = min(len(y), NA - i); x[i:i + k] += y[:k] * g
        else: S.somar(x, y, t0, pan, g)
    return x
def ref(x, db):
    k = int(.1 * SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, NA, k)]); at = en[en > .01 * en.max()]
    return F32(10 ** (db / 20) / (np.sqrt(np.mean(at)) + 1e-12))
def grav(nome):
    """cola os três trechos da gravação na linha do tempo, com respiro curto nas emendas"""
    y = np.zeros((NA, 2), F32); f = sf.SoundFile(str(DADOS / f'{nome}.wav')); tot = f.frames
    for c, (a, z, t0) in enumerate(CORTES):
        pre, sai = (.03 if c == 0 else .06), (.25, .12, .3)[c]; s0 = tq(a) - pre; s1 = tq(z) + sai if c < 2 else DUR_G
        i0 = int(s0 * SR); f.seek(i0); s = f.read(min(int(s1 * SR), tot) - i0, dtype='float32'); e = int(pre * SR * .8); q = int(sai * SR)
        s[:e] *= np.linspace(0, 1, e, dtype=F32)[:, None]; s[-q:] *= np.linspace(1, 0, q, dtype=F32)[:, None]
        j = max(0, int((t0 - pre) * SR)); y[j:j + len(s)] += s[:NA - j]
    return y
VP = rampa(dict(riff=(0, 0), verso_p=(.62, .85), praca=(.4, .62), subida=(.6, .95), drop1=(1, 1), rapidos=(.8, .88), respiro=(.6, .8), solo=(.85, .92),
                drop2=(1, 1), mansa=(.4, .3), riff2=(.5, .5), volta=(.85, 1), final=(.8, .8))) * CALA
def sc(x, p, solta=.12): return por_canal(lambda c: S.sidechain(c, KICKS, p, solta), x)
def entra(x, db, rev=0.0, pista=True):
    g = ref(x, db); x = np.asarray(x, F32); x *= g
    if pista: x *= VP[:, None]
    mix[:] += x
    if rev: envio[:] += rev * x

print('voz…', flush=True)
voz = grav('vocals'); h = int(.05 * SR); en = np.array([np.mean(voz[i:i + h] ** 2) for i in range(0, NA, h)])
porta = np.convolve((10 * np.log10(en + 1e-12) > -52).astype(F32), np.ones(5) / 5, 'same'); porta = np.interp(TT, (np.arange(len(en)) + .5) * .05, porta).astype(F32)
voz *= porta[:, None]; voz = por_canal(lambda c: S.pico(S.hp(c, 95), 3000, 2.5, .8), voz)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1), 6).clip(1e-10)).astype(F32); rf = np.percentile(nv[nv > .05 * nv.max()][::50], 70)
voz *= np.minimum(2.2, (nv / rf) ** -.4).astype(F32)[:, None]
ct = np.clip(np.log10(nv[::441] / rf + 1e-6) * 2 + 1, 0, 1); ct = np.convolve(ct, np.ones(25) / 25, 'same'); DUCK = np.interp(TT * 100, np.arange(len(ct)), ct).astype(F32); del nv, porta
def duck(x, p): x *= (1 - p * DUCK)[:, None]; return x
voz *= ref(voz, -12.0); g = render('grito'); g = por_canal(lambda c: S.pico(S.hp(c, 110), 3000, 3, .8), g); g *= ref(g, -11.5); voz += g; del g; mix[:] += voz
def sala(x, **k): return por_canal(lambda c: S.reverb(np.repeat(c, 2, 1), **k), x)
mix[:] += sala(voz, seg=3.2, escuro=6200, pre=.045) * F32(.26); del voz
print('banda…', flush=True)
NB = dict(other=dict(riff=(1, 1), verso_p=(.95, .9), praca=(1, 1), rapidos=(.95, .9), respiro=(1.1, 1.1), solo=(1.25, 1.25), mansa=(1, 1), riff2=(1, 1), volta=(.95, .9), final=(1, 1)),
          drums=dict(riff=(1, 1), verso_p=(.6, .35), praca=(1, 1), rapidos=(.3, .25), respiro=(1, .8), solo=(.3, .3), mansa=(1, 1), riff2=(1, 1), volta=(.35, .3), final=(1, 1)),
          bass=dict(riff=(1, 1), verso_p=(.7, .25), praca=(1, 1), rapidos=(.2, .15), respiro=(.9, .6), solo=(.2, .2), mansa=(1, 1), riff2=(1, 1), volta=(.25, .2), final=(1, 1)))
banda = np.zeros((NA, 2), F32)
for st, d in NB.items(): d = {**{n: (0, 0) for n in LIM}, **d}; d['subida'] = (d['praca'][1],) * 2; d['drop1'] = (d['rapidos'][0],) * 2; d['drop2'] = (d['solo'][1], d['mansa'][0]); x = grav(st); x *= rampa(d)[:, None]; banda += x; del x
banda = duck(banda, .12); entra(banda, -16.5, .06, pista=False); del banda
print('faixas…', flush=True)
C_ARP = curva([(0, 900)] + [x for n, f0, f1 in (('praca', 900, 2200), ('subida', 500, 8000), ('drop1', 6000, 6000), ('rapidos', 2500, 4000), ('solo', 4000, 4000), ('final', 900, 900))
                            for x in ((tb(K(n)) + .01, f0), (tb(K(n, 1)) - .01, f1))] + [(DUR + 2, 900)])
C_PIC = curva([(0, 500), (tb(K('subida')), 500), (SIL[0], 9000), (DUR + 2, 9000)])
x = render('picote'); entra(sc(por_canal(lambda c: S.lp_var(c, C_PIC, q=1.4), x), .35), -17, .3); del x
x = render('chop'); entra(por_canal(lambda c: S.pico(S.hp(c, 150), 3000, 3, .8), x), -14, .45); del x
x = render('barre'); entra(por_canal(lambda c: S.pico(S.hp(c, 120), 2500, 2.5, .8), x), -13.5, .2); del x
x = render('guitarra'); entra(sc(por_canal(lambda c: S.distorcao(c, 14.0, 5600), x), .35), -14.5, .12); del x
x = render('lead'); entra(sc(S.delay_pingpong(por_canal(lambda c: S.hp(c, 250), x), .75 * PD, .26, 4, 6000).astype(F32), .4), -15.8, .35); del x
x = render('leadv'); entra(duck(por_canal(lambda c: S.lp(S.hp(c, 250), 5000), x), .5), -20, .35); del x
x = render('arp'); entra(duck(sc(por_canal(lambda c: S.lp_var(S.hp(c, 200), C_ARP, q=1.4), x), .45), .4), -22.5, .35); del x
x = render('pad'); entra(duck(sc(por_canal(lambda c: S.lp(c, 3800), x), .5), .45), -22, .5); del x
x = render('gate'); x = sc(por_canal(lambda c: S.hp(c, 150), x), .35); x *= GATE[:, None]; entra(duck(x, .4), -20.5, .35); del x
x = render('coro'); entra(duck(sc(por_canal(lambda c: S.hp(S.formante_aah(c), 200), x), .4), .35), -22.5, .7); del x
x = render('acid'); entra(sc(por_canal(lambda c: S.hp(c, 120), x), .6, .08), -22.5, .1); del x
x = render('baixo'); entra(sc(por_canal(lambda c: S.lp(c, 2500), x), .85, .08), -17); del x
x = render('reese'); entra(sc(por_canal(lambda c: S.lp(c, 900), x), .6, .1), -16.5); del x
x = render('sub'); entra(sc(por_canal(lambda c: S.lp(c, 240), x), .45), -18.5); del x
for n, db, rev, cor in (('bumbod', -14, 0, 0), ('bumbo', -15, 0, 0), ('bumbof', -19, 0, 300), ('grancassa', -17, .3, 0), ('caixa', -20, .2, 0), ('caixa_seca', -19, .2, 0), ('rufo', -21.5, .2, 0),
                        ('palma', -21.5, .2, 0), ('chimbal', -29.5, .05, 11000), ('aberto', -27.5, .1, 0), ('shaker', -31, .1, 0), ('ride', -28.5, .1, 0), ('aro', -23, .3, 0), ('pratos', -24.5, .2, 0), ('fx', -23.5, .2, 9000)):
    x = render(n); entra(por_canal(lambda c: S.lp(c, cor), x) if cor else x, db, rev, pista=n not in ('fx', 'pratos', 'grancassa')); del x
assert not EV, list(EV)
print('sala…', flush=True)
x = sala(np.array(envio), seg=3.6, escuro=6800, pre=.03) * CALA[:, None]; x *= ref(x, -20); mix[:] += x; del x
mix *= rampa(dict(riff=(1.3, 1.3), verso_p=(.78, .84), praca=(.78, .8), subida=(.7, .88), drop1=(1, 1), rapidos=(.82, .86), respiro=(.72, .8), solo=(.88, .94),
                  drop2=(1.03, 1.06), mansa=(.9, .9), riff2=(1.15, 1.15), volta=(.88, 1), final=(.92, .92)))[:, None]
i0 = int((tg(398.6)) * SR); mix[i0:i0 + SR] *= np.linspace(1, 0, SR, dtype=F32)[:, None]; mix[i0 + SR:] = 0
# master: o mesmo do motor (S.master), um canal por vez
m = por_canal(lambda c: S.hp(c, 28), mix); nivel = np.sqrt(S.lp(np.mean(m ** 2, 1), 8).clip(1e-9)).astype(F32); m *= np.minimum(1, (nivel / np.percentile(nivel[::20], 90)) ** -.35).astype(F32)[:, None]; del nivel
m = np.tanh(1.3 * m / np.abs(m).max()) / np.tanh(F32(1.3))
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
for i in range(0, NA, SR * 30): w.writeframes((m[i:i + SR * 30] * 32767 * .9).astype(np.int16).tobytes())
w.close(); db = lambda a, z: 10 * np.log10(np.mean(m[int(a * SR):int(z * SR)] ** 2) + 1e-12)
print('ok', sys.argv[1], f'{NA / SR:.1f} s; pico {np.abs(m).max():.2f}')
for n, (a, z) in LIM.items(): print(f'  {mmss(tb(a))} {n:8s} {db(tb(a) + .02, tb(z) - .02):6.1f} dB')
print(f'  grito no silêncio {db(SIL[0] + .03, SIL[1] - .02):.1f} dB; guitarra sozinha {db(*SOZINHO):.1f} dB; drop1 A/B {db(tb(D1), tb(D1+64)):.1f}/{db(tb(D1+64), tb(D1+128)):.1f}; drop2 A/B {db(tb(D2), tb(D2+64)):.1f}/{db(tb(D2+64), tb(D2+128)):.1f}')
TMP.cleanup()
