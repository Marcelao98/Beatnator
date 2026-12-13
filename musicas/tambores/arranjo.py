"""Os Tambores da Liberdade (v5 = a percussão da v4, intocada, + a camada de RAVE (stabs, hoover, sirene, acid)
e de TRANCE DE HINO (supersaw bombeando, arpejo, lead; estilo de referência: Above & Beyond, "Alone Tonight", só a forma)
+ dois breakdowns sem percussão + os canhões tocando no ritmo no drop 3). Texto da v4: "Drums of Liberation" de One Piece (Kohei Tanaka; Gear 5) — A PERCUSSÃO É A BASE.
Pedido dele depois da v3 ("ficou calmo demais"): batida pesada, pedrada, percussão muito alta e crescente; começa com
tambor sintetizado, vai aumentando em degraus (como no Clube da Esquina nº 2) e no fim vêm OS CANHÕES do Tchaikovsky.
  Tambores (taiko sintetizado) tocam o groove da partitura (dados/partitura.pdf, arr. de percussão de Sam Man):
  caixa do c. 28–29 = o galope "TAM ta-ta TAM ta-ta TAM ta-ta TAM ta"; bumbo do c. 28 (com o rufo de fusas);
  bongôs/congas do c. 40 (♪. ♪. ♪); cowbell em semínimas; o uníssono final dos c. 64–65.
  A gravação do anime (esticada sem mudar a altura pra cada andamento; grade 0,5188 s / fase 0,348 s) vai por cima.
  Canhões: 8 tiros recortados de uma 1812 com canhões de 105 mm (preparar.sh). Baixo/acid/coro/lead: originais, Ré frígio.
  intro 138,8 bpm (coração do anime + sussurros → os tambores entram no ritmo) → DROP 1 a 144 → ponte 144→154 →
  DROP 2 a 154 → build 154→166 → DROP 3 a 166 com os canhões → o uníssono final → o coração sumindo.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
import fala as F
RNG = np.random.default_rng(1122)
P0, FASE = 0.5188, 0.348; BPM0 = 60 / P0                 # a grade da gravação original (115,65 bpm)
# ---------------------------------------------------------------- mapa de tempo
#        nome, compassos, bpm início, bpm fim
SECOES = [('intro', 16, 138.78, 138.78), ('drop1', 32, 144, 144), ('break1', 16, 144, 144), ('ponte', 8, 144, 154),
          ('drop2', 32, 154, 154), ('break2', 8, 154, 154), ('build', 8, 154, 166), ('drop3', 40, 166, 166), ('fim', 8, 166, 166)]
INI = {}; bpms = []; c = 0
for nome, n, b0, b1 in SECOES:
    INI[nome] = c; c += n; bpms += list(np.linspace(b0, b1, n * 4, endpoint=b0 == b1))
TOTAL = c; BT = np.concatenate([[0], np.cumsum(60 / np.array(bpms))])
def T(c, b=0.0): return float(np.interp(c * 4 + b, np.arange(len(BT)), BT))
def DB(c, b=0): return T(c, b + 1) - T(c, b)             # duração da batida ali
INTRO, D1, PONTE, D2, BUILD, D3, FIM = (INI[k] for k in ('intro', 'drop1', 'ponte', 'drop2', 'build', 'drop3', 'fim'))
BRK1, BRK2 = INI['break1'], INI['break2']
DUR = T(TOTAL) + 7.0
def le(nome):
    x, sr = sf.read(str(AQUI / 'dados' / nome), dtype='float32'); assert sr == S.SR; return x
COR = le('coracao.wav'); COR = COR / np.abs(COR).max() * 0.9; COR_PICO = 24.608 - 24.35
CANHAO = [le(f'canhao-{i}.wav') for i in range(1, 9)]; CANHAO = [x / np.abs(x).max() * 0.95 for x in CANHAO]
def grav(bpm, k0, n):
    g = le(f'grav-{bpm}.wav'); f_ = bpm / BPM0; tg = lambda k: (FASE + k * P0) / f_
    x = g[int(tg(k0) * S.SR):int(tg(k0 + n) * S.SR)].copy(); f = int(0.008 * S.SR)
    x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; return x
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))

# ---------------------------------------------------------------- instrumentos
def taiko(m, vel=1.0, dur=0.5):
    """tambor grande: pele grave com a afinação caindo, baqueta estalando e o corpo de madeira; saturado"""
    n = int(dur * S.SR); tt = np.arange(n) / S.SR; f = S.mtof(m)
    corpo = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-tt / 0.018))) / S.SR) * np.exp(-tt / (dur / 3.2))
    corpo += 0.35 * np.sin(2 * np.pi * np.cumsum(f * 1.59 * (1 + 0.8 * np.exp(-tt / 0.02))) / S.SR) * np.exp(-tt / (dur / 6))
    pele = S.lp(RNG.standard_normal(n), 2600) * np.exp(-tt / 0.022) * 0.9
    estalo = S.hp(RNG.standard_normal(n), 3000) * np.exp(-tt / 0.004) * 0.5
    return np.tanh(2.6 * (corpo + pele + estalo) * vel) / np.tanh(2.6)
def aro(vel=1.0):
    n = int(0.08 * S.SR); tt = np.arange(n) / S.SR
    return (np.sin(2 * np.pi * 1750 * tt) + 0.6 * np.sin(2 * np.pi * 2630 * tt) + 0.5 * S.hp(RNG.standard_normal(n), 2500)) * np.exp(-tt / 0.012) * vel
def bongo(m, vel=1.0):
    n = int(0.22 * S.SR); tt = np.arange(n) / S.SR; f = S.mtof(m)
    s = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.25 * np.exp(-tt / 0.01))) / S.SR) * np.exp(-tt / 0.06) + 0.4 * S.bp(RNG.standard_normal(n), 800, 5000) * np.exp(-tt / 0.008)
    return np.tanh(2 * s) * vel
def cowbell(vel=1.0):
    n = int(0.3 * S.SR); tt = np.arange(n) / S.SR
    s = S.quadrada(545.0, n) + S.quadrada(815.0, n); return S.bp(s, 500, 4500) * np.exp(-tt / 0.07) * vel * 0.5
def reese(m, dur, vel=1.0):
    n = int((dur + 0.3) * S.SR); f = S.mtof(m)
    x = S.serra(f * 0.993, n) + S.serra(f * 1.007, n) + 0.8 * S.seno(f / 2, n)
    tt = np.arange(n) / S.SR
    return S.lp(np.tanh(2.0 * x), 700) * np.minimum(1, tt / 0.8) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.1)) * vel
def canhao(i, g=1.0, dur=None):
    x = CANHAO[i % 8] * g
    if dur:                                              # tiro curto, pra caber no ritmo
        n = int(dur * S.SR); x = x[:n].copy(); f = int(0.04 * S.SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x
exec(open(AQUI.parent / 'mountain-king/rave.py').read())     # hoover, stab, sirene, bumbo_rave
def coracao(g=1.0): return COR * g

# ---------------------------------------------------------------- o groove da partitura (posições em semicolcheias)
CX_A = [(0, 1), (2, .5), (3, .5), (4, 1), (6, .5), (7, .5), (8, 1), (10, .5), (11, .5), (12, 1), (14, .6)]          # c. 28
CX_B = [(0, 1), (2, .5), (3, .5), (4, .7), (5, .5), (6, .5), (7, .5), (8, 1)]                                       # c. 29
BD_A = [(0, 1), (3, .6), (4, 1), (6, .55), (7, .55), (8, 1), (10, .45), (10.5, .5), (11, .55), (11.5, .6), (12, 1), (14, .55), (15, .6)]   # c. 28
BD_B = [(0, 1), (2, .45), (2.5, .5), (3, .55), (3.5, .6), (4, 1), (8, 1), (10, .45), (10.5, .5), (11, .55), (11.5, .6), (12, 1), (14, .55), (15, .6)]  # c. 29
BONGO = [(0, 1, 67), (3, 1, 67), (6, .7, 62), (8, 1, 67), (10, .5, 62), (10.5, .5, 62), (11, .6, 62), (14, .6, 62), (15, .6, 62)]   # c. 40
CONGA = [(0, 1, 55), (3, 1, 55), (6, .8, 50), (14, .7, 50)]
HARM_S = [38, 38, 39, 38, 38, 34, 39, 33]               # sinistro (Ré frígio): drop 1
HARM_H = [38, 34, 41, 36, 38, 34, 43, 33]               # hino (Ré menor: i–VI–III–VII | i–VI–iv–V): breakdowns, drops 2 e 3
ACORDE = {38: [2, 5, 9], 39: [3, 7, 10], 34: [10, 2, 5], 33: [9, 1, 4], 41: [5, 9, 0], 36: [0, 4, 7], 43: [7, 10, 2]}
def arpejo(r): n = voicing(r, 62); return [n[0], n[1], n[2], n[0] + 12, n[2], n[1], n[2], n[0] + 12]
HINO_A = [(0, 1.5, 69), (1.5, .5, 67), (2, 2, 65), (4, 1.5, 70), (5.5, .5, 69), (6, 2, 65), (8, 1.5, 72), (9.5, .5, 70), (10, 2, 69),
          (12, 1.5, 67), (13.5, .5, 69), (14, 2, 64), (16, 1.5, 69), (17.5, .5, 67), (18, 2, 65), (20, 1.5, 70), (21.5, .5, 72), (22, 2, 74),
          (24, 1.5, 74), (25.5, .5, 72), (26, 2, 70), (28, 2, 69), (30, 1, 73), (31, 1, 76)]
HINO_B = [(0, 1.5, 77), (1.5, .5, 76), (2, 2, 74), (4, 1.5, 74), (5.5, .5, 72), (6, 2, 70), (8, 1.5, 72), (9.5, .5, 74), (10, 2, 77),
          (12, 1.5, 76), (13.5, .5, 74), (14, 2, 72), (16, 1.5, 77), (17.5, .5, 76), (18, 2, 74), (20, 1.5, 74), (21.5, .5, 77), (22, 2, 79),
          (24, 1.5, 79), (25.5, .5, 77), (26, 2, 74), (28, 2, 76), (30, 2, 73)]
def voicing(r, lo): return sorted(lo + (p - lo) % 12 for p in ACORDE[r])
RIFF = [0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 12, 0, 7, 0, 10, 12]
LEAD1 = [(0, 3, 69), (3, 1, 70), (4, 4, 69), (8, 3, 67), (11, 1, 65), (12, 4, 69), (16, 3, 70), (19, 1, 69),
         (20, 2, 65), (22, 2, 70), (24, 2, 67), (26, 2, 70), (28, 3, 69), (31, 1, 73)]
LEAD2 = [(0, 3, 74), (3, 1, 75), (4, 2, 74), (6, 2, 72), (8, 3, 70), (11, 1, 67), (12, 4, 74), (16, 2, 77), (18, 2, 75),
         (20, 2, 74), (22, 2, 70), (24, 2, 75), (26, 2, 79), (28, 3, 76), (31, 1, 73)]
KICKS = []
def kick(t, v=1.0): ev('bumbo', t, S.bumbo_duro, v); KICKS.append(t)
def tambores(c, v=1.0, alto=True, grave=True):
    q = DB(c) / 4; par = (c % 2 == 0)
    if grave:
        for p, a in (BD_A if par else BD_B): ev('taiko_g', T(c) + p * q, taiko, 36 if a >= 1 else 38, a * v, 0.55 if a >= 1 else 0.3, pan=-0.15)
    if alto:
        for p, a in (CX_A if par else CX_B): ev('taiko_a', T(c) + p * q, taiko, 48 if a >= 1 else 50, a * v, 0.3, pan=0.2)
def rufo(c0, b0, c1, b1, v=1.0, n=64, faixa='caixa'):
    t0, t1 = T(c0, b0), T(c1, b1)
    for i in range(n): fr = i / n; ev(faixa, t0 + (t1 - t0) * fr ** 0.85, S.caixa_pesada, v * (0.12 + 0.88 * fr ** 1.5))

# ---------------------------------------------------------------- intro: o coração do anime e os sussurros
for c in range(INTRO, 12): ev('coracao', T(c) - COR_PICO, coracao)
for m in (26, 38, 45): ev('drone', T(2), reese, m, T(15, 3) - T(2), 0.8)
QUEM = {'A': ('pm_alex', -0.35, 1.0), 'B': ('pm_santa', 0.35, 0.92)}
FALAS = [('A', 2, 0, 'Ei.', 0.95), ('B', 3, 2, 'O que foi, cara?', 1.05), ('A', 5, 0, 'Ei... cê tá escutando isso?', 1.05),
         ('B', 7, 2, 'Isso o quê?', 1.1), ('A', 8, 2, 'Os tambores.', 0.95), ('B', 9, 3, 'O quê? Cê tá louco?', 1.1),
         ('A', 11, 0, 'Sim, cara. Os tambores.', 1.0)]
for quem, c, b, txt, vel in FALAS:
    voz, pan, form = QUEM[quem]; t = T(c, b)
    ev('voz', t, lambda a=(txt, voz, vel, True, form): F.falar(*a), pan=pan, g=0.3 + 0.8 * (t - T(2)) / (T(12) - T(2)))
# c. 13–16: os tambores entram no ritmo — TAM, TAM, TAM, TAM → dobrando → o galope → silêncio
for j in range(8): ev('taiko_g', T(12, j), taiko, 36, 0.45 + 0.05 * j, 0.6)
for j in range(8): ev('taiko_g', T(14, j / 2), taiko, 36 if j % 2 == 0 else 38, 0.8 + 0.02 * j, 0.45)
for j in range(8): ev('taiko_a', T(14, j / 2), taiko, 48, 0.5 + 0.05 * j, 0.3, pan=0.2)
for p, a in CX_A[:8]: ev('taiko_a', T(15) + p * DB(15) / 4, taiko, 48, a, 0.3, pan=0.2); ev('taiko_g', T(15) + p * DB(15) / 4, taiko, 36, a, 0.4, pan=-0.15)
ULT = [(pan, g, F.falar('Você está escutando os tambores da liberdade?', v, 0.95, True, f))
       for v, f, pan, g in (('pm_alex', 1.0, 0.0, 1.0), ('pm_santa', 0.92, 0.55, 0.8), ('pm_alex', 1.1, -0.55, 0.7), ('pm_santa', 0.85, 0.2, 0.6))]
for pan, g, x in ULT: ev('todos', T(15, 2.9) - len(x) / S.SR, lambda x=x: x, pan=pan, g=g)
ev('fx', T(12), S.subida, T(15, 3) - T(12), 0.9); rufo(14, 0, 15, 3, 0.7, 40)

# ---------------------------------------------------------------- os três drops, cada um mais pesado
TAM = F.falar('Os tambores.', 'pm_alex', 0.95, True, 1.0)
for d, n, bpm, nivel in ((D1, 32, 144, 1), (D2, 32, 154, 2), (D3, 40, 166, 3)):
    ev('fx', T(d), S.impacto, 1.0); ev('pratos', T(d), S.prato, 1.0); ev('gc', T(d), S.gran_cassa, 1.0)
    ev('grav', T(d + (8 if nivel == 1 else 0)), grav, bpm, 134 if nivel < 3 else 102, (n - (8 if nivel == 1 else 0)) * 4)
    for c in range(d, d + n):
        i_c = c - d; r = (HARM_S if nivel == 1 else HARM_H)[i_c % 8]; q = DB(c) / 4; meio = i_c >= n // 2
        rajada = nivel >= 2 and c % 8 == 7               # rajada de bumbo no fim de cada 8 compassos
        tambores(c, 1.0, alto=True, grave=True)
        if i_c % 2 == 0: ev('gc', T(c), S.gran_cassa, 0.8)
        for j in range(4):
            tb = T(c, j)
            if rajada and j == 3:
                for k in range(8 if nivel == 3 else 4): kick(tb + k * q * (0.5 if nivel == 3 else 1), 0.8 + 0.025 * k)
            else: kick(tb)
            for k in (1, 2, 3): ev('baixo', tb + k * q, S.nota_baixo, r, q * 0.75, 1.0 if k != 2 else 0.85)
            ev('aberto', tb + 2 * q, S.chimbal, True, 0.55, pan=-0.15)
            if nivel >= 2 or meio:
                for k in range(4): ev('chimbal', tb + k * q, S.chimbal, False, 0.35 + (0.3 if k == 2 else 0), pan=0.25)
            if j % 2: ev('palma', tb, S.palma, 0.9); ev('caixa', tb, S.caixa_pesada, 0.9 if nivel >= 2 else 0.6)
            if nivel >= 2 or meio: ev('cowbell', tb, cowbell, 0.8 if j == 0 else 0.55, pan=0.4)
            for k in range(4):
                i = j * 4 + k
                if nivel >= 2 or i % 2 == 0: ev('acid', tb + k * q, S.nota_acid, r + 12 + RIFF[i], q * 0.8, 0.9, i % 4 == 0, 900 + 500 * nivel, pan=0.1 * (-1) ** i)
        if meio or nivel >= 2:
            for p, a, m in BONGO: ev('bongo', T(c) + p * q, bongo, m, a, pan=-0.45)
            for p, a, m in CONGA: ev('bongo', T(c) + p * q, bongo, m - 12, a, pan=0.45)
        if c % 4 == 3 and not rajada:
            for k, m in enumerate((50, 50, 47, 47, 45, 43, 41, 38)): ev('taiko_a', T(c, 3 + k / 8), taiko, m, 0.7 + 0.04 * k, 0.3, pan=-0.5 + k / 7)
        for i_, m in enumerate(voicing(r, 57)): ev('coro', T(c), S.nota_coro, m, DB(c) * 4 * 0.97, 0.5, pan=(i_ - 1) * 0.5)
        # --- a camada de rave e de trance (a percussão acima não muda)
        ac = voicing(r, 62)
        for p_ in ((3, 6, 11, 14) if nivel == 1 else (6, 14)): ev('stab', T(c) + p_ * q, stab, ac + [ac[0] + 12], 0.9, 0.14)
        if nivel >= 2 or meio:
            for m in voicing(r, 57) + voicing(r, 69): ev('saw', T(c), S.nota_pad, m, DB(c) * 4 * 0.96, 0.5, 0.01, 0.25)
        if nivel >= 2:
            arp = arpejo(r)
            for k in range(16): ev('pluck', T(c) + k * q, S.nota_pluck, arp[k % 8] + 12, 0.6, 0.12, pan=0.5 * (-1) ** k)
        if c % 8 == 0 and c > d: ev('pratos', T(c), S.prato, 0.8); ev('fx', T(c), S.impacto, 0.6)
        if nivel == 3:                                   # OS CANHÕES, no ritmo: 1º tempo → os acentos dos bongôs (♪. ♪. ♪) → todo tempo → rajada
            if i_c < 16:
                if i_c % 2 == 0: ev('canhao', T(c) - 0.03, canhao, i_c, 1.0, pan=0.35 * (-1) ** (i_c // 2))
            elif i_c < 32:
                for k, p_ in enumerate((0, 3, 6)):
                    ev('canhao', T(c) + p_ * q - 0.03, canhao, i_c + k, 1.0 if k == 0 else 0.85, 1.6 if k == 2 else 3 * q + 0.05, pan=(-0.4, 0.4, 0.0)[k])
            elif i_c < n - 1:
                for j in range(4): ev('canhao', T(c, j) - 0.03, canhao, i_c + j, 1.0 if j % 2 == 0 else 0.85, 4 * q + 0.05, pan=0.4 * (-1) ** j)
            else:
                for k in range(8): ev('canhao', T(c, k / 2) - 0.03, canhao, k, 0.7 + 0.04 * k, 2 * q + 0.05, pan=-0.5 + k / 7)
    for k, c in enumerate(range(d + 7, d + n, 8)): ev('chop', T(c, 1), lambda: TAM, pan=0.4 * (-1) ** k)
    if nivel >= 2:                                       # o hino: 2ª metade do drop 2, o drop 3 inteiro (com o hoover dobrando)
        for c0, L in (((16, HINO_A), (24, HINO_B)) if nivel == 2 else ((0, HINO_A), (8, HINO_B), (16, HINO_A), (24, HINO_B), (32, HINO_B))):
            for b_, dd, m in L:
                ev('lead', T(d + c0, b_), S.nota_lead, m, dd * DB(d) * 0.92, 0.85)
                if nivel == 3: ev('hoover', T(d + c0, b_), hoover, m - 12, dd * DB(d) * 0.9, 0.8, 7.0 if dd >= 1.5 else 2.0)
ev('fx', T(D1 + 16), S.impacto, 0.9); ev('fx', T(D2 + 16), S.impacto, 0.9)

# ---------------------------------------------------------------- o pulso baixinho da intro e as sirenes antes dos drops
for c in range(4, 12):
    for j in range(4): ev('pulso', T(c, j), S.bumbo, 0.8); ev('pulso', T(c, j + 0.5), S.chimbal, False, 0.5)
for c0, c1 in ((14, 15), (PONTE + 6, PONTE + 7), (BUILD + 5, BUILD + 7)): ev('sirene', T(c0), sirene, T(c1, 3) - T(c0), 50, 1.0)

# ---------------------------------------------------------------- breakdown 1 (16 c.): a percussão sai; pad, arpejo, o hino no pluck, sussurros
ev('fx', T(BRK1), S.impacto, 1.0); ev('pratos', T(BRK1), S.prato, 0.9)
for i_c in range(16):
    c = BRK1 + i_c; r = HARM_H[i_c % 8]; q = DB(c) / 4
    for m in voicing(r, 57) + [r, r + 12]: ev('pad_b', T(c), S.nota_pad, m, DB(c) * 4 * 0.98, 0.5, 0.3, 1.0)
    if i_c >= 4:
        arp = arpejo(r)
        for k in range(16): ev('pluck_b', T(c) + k * q, S.nota_pluck, arp[k % 8] + 12, 0.5, 0.14, pan=0.5 * (-1) ** k)
    if i_c % 2 == 0 and i_c < 12: ev('coracao2', T(c) - COR_PICO, coracao)
for b_, dd, m in HINO_A: ev('lead_b', T(BRK1 + 8, b_), S.nota_pluck, m + 12, 0.9, 0.45); ev('lead_b', T(BRK1 + 8, b_), S.nota_lead, m, dd * DB(BRK1) * 0.9, 0.35)
for c, txt, quem, g in ((BRK1 + 1, 'Cê tá escutando?', 'B', 0.8), (BRK1 + 5, 'Os tambores.', 'A', 0.9), (BRK1 + 13, 'Eles tão voltando.', 'B', 1.0)):
    voz, pan, form = QUEM[quem]; ev('voz', T(c, 1), lambda a=(txt, voz, 0.95, True, form): F.falar(*a), pan=pan, g=g)
ev('fx', T(BRK1 + 12), S.subida, T(PONTE) - T(BRK1 + 12), 0.7)
for c in range(PONTE, PONTE + 8):
    for m in voicing(38, 57) + [38]: ev('pad_b', T(c), S.nota_pad, m, DB(c) * 4 * 0.98, 0.45, 0.2, 0.5)
# ---------------------------------------------------------------- breakdown 2 (8 c.): curto, o hino mais alto, o sussurro de todos
ev('fx', T(BRK2), S.impacto, 1.0); ev('pratos', T(BRK2), S.prato, 0.9)
for i_c in range(8):
    c = BRK2 + i_c; r = HARM_H[i_c % 8]; q = DB(c) / 4; arp = arpejo(r)
    for m in voicing(r, 57) + [r, r + 12]: ev('pad_b', T(c), S.nota_pad, m, DB(c) * 4 * 0.98, 0.55, 0.3, 1.0)
    for k in range(16): ev('pluck_b', T(c) + k * q, S.nota_pluck, arp[k % 8] + 12, 0.55, 0.14, pan=0.5 * (-1) ** k)
    if i_c % 2 == 0: ev('coracao2', T(c) - COR_PICO, coracao)
for b_, dd, m in HINO_B: ev('lead_b', T(BRK2, b_), S.nota_lead, m, dd * DB(BRK2) * 0.9, 0.5)
voz, pan, form = QUEM['A']; ev('voz', T(BRK2 + 5, 1), lambda a=('Os tambores da liberdade.', voz, 0.9, True, form): F.falar(*a), g=1.0)

# ---------------------------------------------------------------- ponte (144 → 154): só tambor e sussurro, acelerando
for c in range(PONTE, PONTE + 8):
    i_c = c - PONTE; q = DB(c) / 4
    if i_c < 4:
        for j in range(4): ev('taiko_g', T(c, j), taiko, 36, 0.85, 0.6)
        for p, a, m in BONGO: ev('bongo', T(c) + p * q, bongo, m, a, pan=-0.45)
        ev('coracao2', T(c) - COR_PICO, coracao)
    else:
        tambores(c, 0.9 + 0.03 * (i_c - 4))
        for j in range(4):
            if c == PONTE + 7 and j == 3: break
            for k in range((1, 1, 2, 4)[i_c - 4]): kick(T(c, j) + k * DB(c) / (1, 1, 2, 4)[i_c - 4], 0.75 + 0.06 * (i_c - 4))
for c, txt, quem, g in ((PONTE, 'Os tambores.', 'A', 0.9), (PONTE + 2, 'Os tambores...', 'B', 1.0)):
    voz, pan, form = QUEM[quem]; ev('voz', T(c, 1), lambda a=(txt, voz, 0.95, True, form): F.falar(*a), pan=pan, g=g)
ev('fx', T(PONTE + 4), S.subida, T(PONTE + 7, 3) - T(PONTE + 4), 0.9); rufo(PONTE + 6, 0, PONTE + 7, 3, 0.8, 40)

# ---------------------------------------------------------------- build (154 → 166): dobrando até virar rufo; um canhão avisa
for c in range(BUILD, BUILD + 8):
    i_c = c - BUILD; div = (1, 1, 2, 2, 4, 4, 8, 8)[i_c]
    for j in range(4):
        if c == BUILD + 7 and j == 3: break
        for k in range(div):
            t = T(c, j) + k * DB(c) / div
            ev('taiko_g', t, taiko, 36, 0.6 + 0.05 * i_c, 0.5 if div <= 2 else 0.25)
            if i_c >= 2: ev('taiko_a', t, taiko, 48, 0.5 + 0.06 * i_c, 0.25, pan=0.2)
        if i_c >= 4: kick(T(c, j), 0.7 + 0.05 * i_c)
    if i_c < 4: ev('coracao2', T(c) - COR_PICO, coracao)
for pan, g, x in ULT: ev('todos', T(BUILD + 7, 2.9) - len(x) / S.SR, lambda x=x: x, pan=pan, g=g)
ev('fx', T(BUILD), S.subida, T(BUILD + 7, 3) - T(BUILD), 1.0); rufo(BUILD + 4, 0, BUILD + 7, 3, 0.9, 96)
ev('canhao', T(BUILD) - 0.03, canhao, 6, 0.8)

# ---------------------------------------------------------------- fim: o uníssono dos c. 64–65, canhões, o coração sumindo
def golpe(t, v=1.0, i=0):
    ev('taiko_g', t, taiko, 36, v, 0.6); ev('taiko_a', t, taiko, 48, v, 0.35); ev('gc', t, S.gran_cassa, v); ev('caixa', t, S.caixa_pesada, v)
    ev('canhao', t - 0.03, canhao, i, v, pan=0.3 * (-1) ** i); KICKS.append(t); ev('bumbo', t, S.bumbo_duro, v)
for j in range(4): golpe(T(FIM, j), 1.0, j)                                # c. 64: quatro semínimas fff
for k, b in enumerate((0.5, 1.0, 2.0, 2.75)): golpe(T(FIM + 1, b), 1.0, 4 + k)   # c. 65
ev('fx', T(FIM), S.impacto, 1.0); ev('pratos', T(FIM), S.prato, 1.0); ev('pratos', T(FIM + 1, 2.75), S.prato, 1.0); ev('fx', T(FIM + 1, 2.75), S.impacto, 1.0)
for m in (26, 38, 50, 57, 62): ev('fim', T(FIM + 1, 2.75), S.nota_pad, m, 5.0, 0.6, 0.02, 4.0)
for i, c in enumerate(range(FIM + 3, FIM + 8)): ev('coracao3', T(c) - COR_PICO, coracao, 0.8 ** i)
LIB = F.falar('da liberdade.', 'pm_alex', 0.9, True, 1.0)
ev('todos', T(FIM + 4, 2), lambda: LIB)
KICKS.sort()

# ---------------------------------------------------------------- render e mix (float32, uma trilha viva por vez)
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA) / S.SR
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []): S.somar(x, np.asarray(fn(*args), dtype=np.float32), max(t0, 0), pan, g)
    return x
def curva(p, log=True):
    xs, ys = zip(*sorted(p)); return (np.exp(np.interp(TT, xs, np.log(ys))) if log else np.interp(TT, xs, ys)).astype(np.float32)
MIX = np.zeros((NA, 2), dtype=np.float32)
def poe(x, g): MIX[:] += x * g
SC = lambda x, p=0.75: S.sidechain(x, KICKS, p).astype(np.float32)
def sat(x, g): return (np.tanh(g * x) / np.tanh(g)).astype(np.float32)
z = render('coracao')
z = S.lp_var(z, curva([(0, 110), (T(8), 500), (T(12), 5000), (DUR, 5000)]), q=0.7) * curva([(0, 0.06), (T(6), 0.25), (T(11), 0.8), (DUR, 0.8)])[:, None]
poe(z + 0.3 * S.reverb(z, 3.0, escuro=2500), 2.0)
z = render('coracao2'); poe(z + 0.3 * S.reverb(z, 2.5, escuro=3000), 0.9)
z = render('coracao3'); poe(z + 0.5 * S.reverb(z, 4.0, escuro=2500), 0.9)
poe(S.lp_var(render('drone'), curva([(0, 150), (T(12), 300), (T(16), 1500)]), q=1.0) * curva([(0, 0.2), (T(15), 1.0), (DUR, 1.0)])[:, None], 0.2)
# --- a percussão: a base de tudo, alta, e mais alta a cada drop
SOBE = curva([(0, 0.7), (T(D1), 0.85), (T(D2), 0.85), (T(D2) + 0.01, 1.0), (T(D3), 1.0), (T(D3) + 0.01, 1.15), (DUR, 1.15)])[:, None]
z = sat(render('taiko_g'), 1.6); poe((z + 0.18 * S.reverb(z, 1.6, escuro=3500)) * SOBE, 1.25)
z = sat(render('taiko_a'), 1.6); poe((z + 0.2 * S.reverb(z, 1.4, escuro=5000)) * SOBE, 1.0)
z = render('gc'); poe(z + 0.25 * S.reverb(z, 2.5, escuro=2500), 1.0)
z = sat(render('bumbo'), 1.3); poe(z, 1.25)
z = render('caixa'); poe((z + 0.2 * S.reverb(z, 1.2)) * SOBE, 0.55)
z = render('bongo'); poe((z + 0.15 * S.reverb(z, 1.0)) * SOBE, 0.6)
poe(render('cowbell') * SOBE, 0.3)
z = render('palma'); poe(z + 0.2 * S.reverb(z, 1.2), 0.4)
poe(render('chimbal'), 0.15); poe(render('aberto'), 0.22)
z = S.hp(render('grav'), 140); poe(SC(z, 0.3) * SOBE, 1.5)
z = render('canhao'); poe(z + 0.25 * S.reverb(z, 3.5, escuro=4000), 1.5)
# --- o resto fica por baixo
poe(SC(render('baixo'), 0.9), 0.7)
z = render('acid'); poe(SC(z + 0.2 * (S.delay_pingpong(z, DB(D2) * 0.75, 0.4, 4) - z), 0.5), 0.3)
z = S.lp_var(render('pulso'), curva([(0, 100), (T(12), 350), (DUR, 350)]), q=0.7) * curva([(0, 0.15), (T(12), 0.6), (DUR, 0.6)])[:, None]; poe(z, 0.5)
z = render('stab'); poe(SC(z + 0.2 * S.reverb(z, 1.2), 0.3), 0.55)
z = S.lp(render('saw'), 5000); poe(SC(z, 0.85), 0.5)
z = render('pluck'); poe(SC(z + 0.35 * (S.delay_pingpong(z, DB(D2) * 0.75, 0.45, 4) - z), 0.5), 0.3)
z = render('hoover'); poe(SC(z, 0.4), 0.35)
z = render('sirene'); poe(z + 0.3 * S.reverb(z, 2.0), 0.3)
z = S.lp(render('pad_b'), 3000); poe(z + 0.5 * S.reverb(z, 4.0), 0.4)
z = S.lp_var(render('pluck_b'), curva([(0, 700), (T(BRK1), 700), (T(PONTE), 7000), (T(BRK2), 2500), (T(BUILD), 7000), (DUR, 7000)]), q=1.2)
poe(z + 0.4 * S.reverb(z, 3.0) + 0.35 * (S.delay_pingpong(z, DB(BRK1) * 0.75, 0.45, 4) - z), 0.5)
z = render('lead_b'); poe(z + 0.5 * S.reverb(z, 3.5), 0.4)
z = S.formante_aah(render('coro')); poe(SC(z + 0.5 * S.reverb(z, 3.0), 0.6), 0.2)
z = render('lead'); poe(SC(z + 0.35 * S.reverb(z, 3.0) + 0.3 * (S.delay_pingpong(z, DB(D3) * 0.75, 0.45, 5) - z), 0.45), 0.55)
z = S.hp(render('voz'), 150); poe(z + 0.22 * S.reverb(z, 2.2, escuro=5000) + 0.12 * (S.delay_pingpong(z, DB(0) * 0.75, 0.35, 3) - z), 1.8)
z = S.hp(render('todos'), 150); poe(z + 0.4 * S.reverb(z, 3.5, escuro=6000) + 0.3 * (S.delay_pingpong(z, DB(0) * 0.75, 0.5, 5) - z), 1.0)
z = S.hp(render('chop'), 200); poe(z + 0.3 * S.reverb(z, 2.0) + 0.3 * (S.delay_pingpong(z, DB(D2) * 0.75, 0.45, 4) - z), 1.0)
poe(render('fx'), 0.35); z = render('pratos'); poe(z + 0.3 * S.reverb(z, 2.5), 0.35)
z = render('fim'); poe(z + 0.6 * S.reverb(z, 5.0), 0.3); del z
assert not EV, list(EV)
for c in (15, PONTE + 7, BUILD + 7):                     # 1 tempo de silêncio antes de cada drop
    i0, i1 = int(T(c, 3) * S.SR), int(T(c + 1) * S.SR)
    MIX[i0:i1] *= np.clip(1 - np.linspace(0, 1, i1 - i0) / 0.3, 0, 1)[:, None] ** 2
x = S.master(MIX.astype(np.float64)); x[-S.SR * 3:] *= np.linspace(1, 0, S.SR * 3)[:, None]
def db(a, b):
    s = x[int(a * S.SR):int(b * S.SR)]; return 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)')
for nome, a, b in (('intro 1-4', 0, 4), ('intro 9-12', 8, 12), ('tambores entram', 12, 15.7), ('DROP 1a', D1, D1 + 16), ('DROP 1b', D1 + 16, BRK1), ('breakdown 1', BRK1, PONTE),
                   ('ponte', PONTE, PONTE + 7.7), ('DROP 2', D2, BRK2), ('breakdown 2', BRK2, BUILD), ('build', BUILD, BUILD + 7.7), ('DROP 3a', D3, D3 + 16),
                   ('DROP 3b', D3 + 16, D3 + 32), ('DROP 3c', D3 + 32, FIM), ('fim', FIM, TOTAL)):
    print(f'  {int(T(a) // 60)}:{T(a) % 60:04.1f}  {nome:16s} {db(T(a), T(b)):6.1f} dB')
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
