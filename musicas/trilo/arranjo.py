"""O Trilo do Diabo (Tartini, sonata em Sol menor, cadência de L. Auer) como PSYTRANCE: o diabo no violino e no DJ.
Dados: dados/notas.json = a leitura da grade violino + piano feita no Retronator (353 c.).
O violino é o solista o tempo todo (com os trinados de verdade); o DJ (o mesmo diabo) entra com bumbo, baixo rolante,
scratch, tape stop, rewind e note repeat.
  I Larghetto 12/8 (c. 1–23): ♩. = 72,5 (= 145/2), o violino no escuro → bumbo abafado → galope em tercinas → build
  II Allegro (24–161) a 145: groove (24–79) → build (80–83) → DROP 1 (84–161) → tape stop
  III Grave / Allegro assai alternados: grave 1 → DROP 2 → grave 2 (coração) → DROP 3 → grave 3 (build acelerando)
      → DROP 4 → rit. + tape stop
  Cadência: Larghetto livre (violino + delay) → Moderato acelerando (build, trinados ff) → REWIND → DROP FINAL
  (Allegro vivace, 150) → Larghetto → Adagio (os acordes finais).
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict, Counter
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
RNG = np.random.default_rng(1713)
exec(open(AQUI.parent / 'mountain-king/rave.py').read())     # hoover, stab, sirene, bumbo_rave
SR = S.SR

D = json.load(open(AQUI / 'dados/notas.json'))
DU = {int(k): float(v) for k, v in D['duracoes'].items()}
POR_BAR = defaultdict(list)                  # n → [(t, d, m, pauta, ex)]
for p in D['pautas']:
    for n, t, d, ms, liga, ex in p['notas']:
        for m in ms: POR_BAR[n].append((t, d, m, p['nome'], ex))
def linha(n, pauta):
    """a voz de cima: a nota mais aguda de cada ataque (+ o trinado, se tiver)"""
    por = defaultdict(list)
    for t, d, m, p, ex in POR_BAR[n]:
        if p == pauta: por[round(t, 4)].append((m, d, 'tr' in ex, 'ferm' in ex))
    return [(t, *max(por[t])) for t in sorted(por)]
def de_baixo(n):
    """as notas de baixo das cordas duplas/triplas do violino"""
    por = defaultdict(list)
    for t, d, m, p, ex in POR_BAR[n]:
        if p == 'Violino': por[round(t, 4)].append((m, d))
    return [(t, m, d) for t in sorted(por) for m, d in sorted(por[t])[:-1]]
def trilo_passo(n, m):
    """trinado com a nota de cima: meio tom ou tom, conforme as notas em volta"""
    pcs = {x[2] % 12 for k in (n - 1, n, n + 1) for x in POR_BAR[k]}
    return 1 if (m + 1) % 12 in pcs and (m + 2) % 12 not in pcs else 2
TOM = {7: 1.0, 2: 0.8, 0: 0.5, 3: 0.6, 10: 0.5, 5: 0.4, 9: 0.3}       # graus de Sol menor
def harmonia(n, q0, q1, pautas=('Piano D', 'Piano E')):
    soa = [(t, d, m) for t, d, m, p, ex in POR_BAR[n] if p in pautas and t < q1 and t + d > q0]
    if not soa: return None
    w = Counter()
    for t, d, m in soa: w[m % 12] += min(t + d, q1) - max(t, q0)
    if 'Piano E' in pautas and any(p == 'Piano E' for _, _, _, p, _ in POR_BAR[n]):
        baixo = min((m for t, d, m, p, ex in POR_BAR[n] if p == 'Piano E' and t < q1 and t + d > q0), default=None)
    else: baixo = None
    if baixo is None:                         # sem piano: acha a fundamental do acorde do violino
        tot = sum(w.values())
        r = max(range(12), key=lambda r: w[r] + 0.7 * w[(r + 7) % 12] + 0.5 * max(w[(r + 3) % 12], w[(r + 4) % 12])
                + 0.3 * w[(r + 10) % 12] + 0.25 * tot * TOM.get(r, 0))
    else: r = baixo % 12
    pcs = [p for p, _ in w.most_common(4) if p != r]
    return r, [r] + pcs[:3]
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(pcs, lo=55): return sorted(em(p, lo) for p in pcs)
DIN = defaultdict(list)                       # dinâmicas do violino: n → [(q, nível)]
NIV = {'pp': 0.55, 'p': 0.68, 'mf': 0.82, 'f': 1.0, 'ff': 1.1}
for n, fr, pauta, txt in D['marcas']:
    if pauta == 'Violino' and txt in NIV: DIN[n].append((fr * DU[n], NIV[txt]))
NIVEL = {}; ult = 0.68
for n in range(1, 354):
    NIVEL[n] = [(0.0, ult)] + sorted(DIN[n]); ult = NIVEL[n][-1][1]
def nivel(n, t): return [v for q, v in NIVEL[n] if q <= t + 1e-6][-1]

# ---------------------------------------------------------------- instrumentos
def violino(m, dur, vel=1.0, tr=0, demo=False):
    """violino: serra com vibrato, ruído de arco e o corpo (picos em 300 Hz e 2,9 kHz); tr = trinado (semitons);
    demo = o violino do diabo, distorcido"""
    n = int((dur + 0.3) * SR); tt = np.arange(n) / SR; f = S.mtof(m) * np.ones(n)
    if tr: f = f * 2 ** (tr * (np.floor(tt * 14) % 2) / 12)
    if dur > 0.3: f = S.vibrato(f, n, atraso=0.18, taxa=5.8, semitons=0.16)
    s = S.serra(f, n) + 0.08 * S.bp(RNG.standard_normal(n), 2500, 8000)
    s = S.pico(S.pico(s, 300, 5, 1.2), 2900, 6, 1.0)
    s = S.hp(S.lp(s, 7500), 190)
    a = 0.008 if dur < 0.15 else 0.03
    env = S.adsr(n, a, 0.2, 0.85, 0.09, dur)
    if demo: s = S.lp(np.tanh(4 * s), 5000) * 0.7
    return s * env * vel * 0.5
def reese(m, dur, vel=1.0):
    n = int((dur + 0.05) * SR); f = S.mtof(m)
    x = S.serra(f * 0.993, n) + S.serra(f * 1.007, n) + 0.8 * S.seno(f / 2, n)
    x = S.lp(np.tanh(2.2 * x), 800)
    tt = np.arange(n) / SR; env = np.minimum(1, tt / 0.02) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.03))
    return x * env * vel
def bumbo_psy(vel=1.0):
    n = int(0.2 * SR); tt = np.arange(n) / SR
    f = 52 + 300 * np.exp(-tt / 0.012)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.09)
    x += 0.5 * S.hp(RNG.standard_normal(n), 4000) * np.exp(-tt / 0.003)
    return np.tanh(3.0 * x) / np.tanh(3.0) * vel
def scratch(m, dur, mov=8, vel=1.0):
    """scratch de vinil: um pedaço do violino do diabo indo e voltando sob a agulha"""
    src = np.concatenate([np.zeros(int(0.01 * SR)), violino(m, 0.5, 1.0, demo=True) + 0.15 * S.bp(RNG.standard_normal(int(0.8 * SR)), 1000, 5000)])
    n = int(dur * SR); ph = np.arange(n) / n * mov; k = np.floor(ph); u = ph - k
    pr = (1 - np.cos(np.pi * u)) / 2; pos = np.where(k % 2 == 0, pr, 1 - pr) * 0.22 * SR
    y = np.interp(pos, np.arange(len(src)), src) * np.abs(np.sin(np.pi * u)) ** 0.6
    return S.hp(y, 200) * vel

# ---------------------------------------------------------------- mapa de tempo (♩ por minuto; no 12/8, ♩. = 2/3 disso)
#  (1º c., último c., seção, bpm início, bpm fim)
ORDEM = [(1, 4, 'intro', 108.75, 108.75), (5, 12, 'larghetto', 108.75, 108.75), (13, 21, 'galope', 108.75, 108.75),
         (22, 23, 'subida', 108.75, 108.75), (24, 79, 'groove', 145, 145), (80, 83, 'build', 145, 145),
         (84, 161, 'DROP 1', 145, 145), (162, 168, 'grave 1', 60, 52), (169, 217, 'DROP 2', 145, 145),
         (218, 223, 'grave 2', 60, 52), (224, 264, 'DROP 3', 145, 147), (265, 270, 'grave 3', 58, 92),
         (271, 299, 'DROP 4', 147, 150), (300, 301, 'rit', 140, 80), (302, 308, 'cadência', 72, 64),
         (309, 314, 'moderato', 84, 122), (315, 343, 'DROP FINAL', 150, 150), (344, 349, 'larghetto 2', 74, 64),
         (350, 353, 'adagio', 56, 40)]
LIVRE = ('intro', 'grave 1', 'grave 2', 'grave 3', 'cadência', 'moderato', 'larghetto 2', 'adagio', 'rit')
DROPS = ('DROP 1', 'DROP 2', 'DROP 3', 'DROP 4', 'DROP FINAL')
PULSO = {s: (1.5 if a < 24 else 1.0) for a, z, s, b0, b1 in ORDEM}
FIT = {161, 217, 264, 301}                    # tape stop no fim destes compassos
SIL_DEPOIS = {23: 60 / 72.5, 83: 60 / 145, 161: 0.35, 217: 0.35, 264: 0.35, 270: 60 / 92, 301: 0.5, 314: 1.6}
FERM = {}
for n in range(1, 354):
    for t, d, m, p, ex in POR_BAR[n]:
        if 'ferm' in ex:
            for j in range(int(t), int(np.ceil(t + d))): FERM[n, j] = 2.0
SECS = []; SIL = []; cur = 0.0
for a, z, s, b0, b1 in ORDEM:
    nq = sum(DU[n] for n in range(a, z + 1)); grade = {}; t0 = cur; k = 0.0
    for n in range(a, z + 1):
        L = DU[n]; qs = [0.0]; ts = [cur]; j = 0
        while j < L - 1e-6:
            q = min(1.0, L - j); bpm = b0 + (b1 - b0) * (k + j) / max(nq - 1, 1)
            f = FERM.get((n, j), 1.0) if s in LIVRE else 1.0
            cur += q * 60 / bpm * f; j += 1; qs.append(min(j, L)); ts.append(cur)
        grade[n] = (np.array(qs), np.array(ts)); k += L
    SECS.append((a, z, s, t0, cur, grade))
    if z in SIL_DEPOIS: SIL.append((cur, cur + SIL_DEPOIS[z])); cur += SIL_DEPOIS[z]
def tempo(G, n, t): return float(np.interp(t, *G[n]))

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; C_ACID = [(0, 500)]
def kick(t, v=1.0, faixa='bumbo', fn=None): ev(faixa, t, fn or bumbo_psy, v); KICKS.append(t)
def rufo(t0, t1, v=1.0, n=64):
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
REPETE = {22, 23, 83, 313, 314}               # note repeat do DJ (o violino picotado em fusas)
FITAS = []; REWIND = []; H_ULT = (7, [7, 10, 2])
for a, z, s, T0, T1, G in SECS:
    drop = s in DROPS; pul = PULSO[s]; livre = s in LIVRE
    for n in range(a, z + 1):
        L = DU[n]; fr_s = (n - a) / max(1, z - a)
        # --- o violino (sempre o solista)
        for t, m, d, tr, fe in linha(n, 'Violino'):
            ta = tempo(G, n, t); du = max(tempo(G, n, min(t + d, L)) - ta, 0.05); v = nivel(n, t)
            passo = trilo_passo(n, m) if tr else 0
            if n in REPETE:
                st = (tempo(G, n, min(t + 0.125, L)) - ta)
                for i in range(max(1, int(round(du / st)))):
                    ev('violino', ta + i * st, violino, m, st * 0.55, v * (0.7 + 0.3 * i / max(1, du / st)))
                continue
            faixa = 'violinod' if s in ('cadência', 'larghetto 2') else 'violino'
            ev(faixa, ta, violino, m, du, v, passo)
            if drop or s in ('moderato', 'build'):
                ev('demo', ta, violino, m - 12, du, v * (0.8 if s != 'build' else 0.5), passo, True)
            if s == 'DROP FINAL': ev('hoover', ta, hoover, m - 24, du * 0.9, 0.45)
        for t, m, d in de_baixo(n):
            ta = tempo(G, n, t); du = max(tempo(G, n, min(t + d, L)) - ta, 0.05)
            ev('violino2', ta, violino, m, du, 0.6 * nivel(n, t), pan=-0.2)
        # --- o piano
        for pauta in ('Piano D', 'Piano E'):
            for t, m, d, tr, fe in linha(n, pauta):
                ta = tempo(G, n, t); du = max(tempo(G, n, min(t + d, L)) - ta, 0.05)
                if pauta == 'Piano E':
                    if livre or s in ('intro', 'larghetto'): ev('reese', ta, reese, m - (12 if m >= 43 else 0), du, 0.8)
                    elif drop or s in ('groove', 'galope', 'build') and n >= 13:
                        if drop or n >= 48 or s == 'galope':
                            ev('acid', ta, S.nota_acid, m + (12 if m < 48 else 0), du * 0.8, 0.9, t % 1 == 0, 900, pan=-0.15)
                else:
                    if s in ('groove', 'galope', 'subida', 'build'):
                        ev('pluck', ta, S.nota_pluck, m + 12, 0.7, 0.14, pan=0.25)
        for t in sorted({round(t, 4) for t, d, m, p, ex in POR_BAR[n] if p == 'Piano D'}):
            ms = sorted(m for tt, d, m, p, ex in POR_BAR[n] if p == 'Piano D' and round(tt, 4) == t)
            d = max(dd for tt, dd, m, p, ex in POR_BAR[n] if p == 'Piano D' and round(tt, 4) == t)
            ta = tempo(G, n, t); du = max(tempo(G, n, min(t + d, L)) - ta, 0.05)
            if livre or s in ('intro', 'larghetto'):
                for i_, m in enumerate(ms): ev('pad', ta, S.nota_pad, m, du, 0.55, 0.15, 1.2, pan=(i_ - 1) * 0.4)
            elif drop and len(ms) >= 2: ev('stab', ta, stab, voicing({x % 12 for x in ms}, 62), 0.5, min(du, 0.12))
        # --- o DJ: a bateria e o baixo, por pulso
        q = 0.0
        while q < L - 1e-6:
            if L - q < 0.5 * pul: break
            tb = tempo(G, n, q); dt = tempo(G, n, min(q + pul, L)) - tb
            h = harmonia(n, q, q + pul) or (harmonia(n, 0, L, ('Violino',)) if s.startswith('DROP F') or s in ('cadência', 'moderato', 'larghetto 2') else None) or H_ULT
            H_ULT = h; r = em(h[0], 31)
            if s in ('galope', 'subida') or (s == 'larghetto' and n >= 5):
                muf = s == 'larghetto'
                kick(tb, 0.65 if muf else 1.0, 'bumbof' if muf else 'bumbo', S.bumbo if muf else None)
                for k in (1, 2): ev('baixo', tb + k * dt / 3, S.nota_baixo, r, dt / 3 * 0.8, 0.6 if muf else 0.95)
                if not muf:
                    for k in range(3): ev('chimbal', tb + k * dt / 3, S.chimbal, False, 0.35 + 0.25 * (k == 2), pan=0.25)
                    ev('aberto', tb + dt * 2 / 3, S.chimbal, True, 0.45, pan=-0.15)
                    if n >= 17 and q in (1.5, 4.5): ev('palma', tb, S.palma, 0.8)
            elif s in ('groove', 'build') or drop:
                kick(tb, 1.0)
                for k in (1, 2, 3): ev('baixo', tb + k * dt / 4, S.nota_baixo, r, dt / 4 * 0.75, 1.0 if k != 2 else 0.85)
                if drop or n >= 32:
                    ev('aberto', tb + dt / 2, S.chimbal, True, 0.55, pan=-0.15)
                if drop or n >= 40:
                    for k in range(4): ev('chimbal', tb + k * dt / 4, S.chimbal, False, 0.4 + (0.3 if k == 2 else 0), pan=0.25)
                if (drop or n >= 56) and q == 1: ev('palma', tb, S.palma, 0.9)
                if drop and q == 0 and (n - a) % 8 == 0: ev('pratos', tb, S.prato, 0.7)
                if drop and q == 0 and n % 2 == 0:
                    for i_, m in enumerate(voicing(h[1][:3], 57)): ev('coro', tb, S.nota_coro, m, dt * 1.9, 0.5, pan=(i_ - 1) * 0.5)
                # scratch no último tempo de cada 16 compassos (e no fim de cada drop)
                if drop and q + pul >= L - 1e-6 and ((n - a) % 16 == 15 or n == z - 1):
                    ult_m = max((x[2] for x in POR_BAR[n] if x[3] == 'Violino'), default=79)
                    ev('scratch', tb, scratch, ult_m, dt, 8, 1.0)
            elif s == 'rit':
                kick(tb, 0.9)
                for k in (1, 2, 3): ev('baixo', tb + k * dt / 4, S.nota_baixo, r, dt / 4 * 0.75, 0.9)
            elif s == 'grave 2':                       # o coração do sonho
                ev('bumbof', tb, S.bumbo, 0.7 if q % 2 == 0 else 0.0); ev('bumbof', tb + dt * 0.35, S.bumbo, 0.45 if q % 2 == 0 else 0.0)
            elif s == 'grave 3' and n >= 267:
                k = 1 if n < 269 else 2
                for i in range(k): kick(tb + i * dt / k, 0.6 + 0.3 * fr_s, 'bumbof', S.bumbo)
            elif s == 'moderato' and n >= 311:
                k = 1 if n < 313 else 2
                for i in range(k): kick(tb + i * dt / k, 0.6 + 0.3 * fr_s, 'bumbof', S.bumbo)
            if livre and s not in ('rit',) and q == 0:  # chão: sub na fundamental
                ev('sub', tb, reese, em(h[0], 31), tempo(G, n, L) - tb, 0.45)
            q += pul
    # --- efeitos por seção
    if s == 'intro': ev('fx', T0, S.impacto, 0.8); ev('tp', T0, S.timpano, 43, 0.8)
    if s == 'larghetto': C_ACID += [(T0, 500)]
    if s == 'galope': ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 0.9); C_ACID += [(T0, 600), (T1, 1800)]
    if s == 'subida': rufo(T0, T1, 0.9); ev('sir', T0, sirene, T1 - T0, 50, 0.8); C_ACID += [(T1, 4000)]
    if s == 'groove': ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 1.0); C_ACID += [(T0, 600), (G[48][1][0], 900), (T1, 2200)]
    if s == 'build': rufo(T0, T1, 1.0); ev('sir', T0, sirene, T1 - T0, 50, 1.0); C_ACID += [(T1, 5000)]
    if drop: ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 1.0); C_ACID += [(T0, 3000), (T1 - 0.01, 3500)]
    if s.startswith('grave'): ev('fx', T0, S.impacto, 0.9); ev('tp', T0, S.timpano, 43, 1.0); C_ACID += [(T0, 600)]
    if s == 'grave 3': rufo(G[267][1][0], T1, 1.0); ev('sir', G[266][1][0], sirene, T1 - G[266][1][0], 50, 1.0)
    if s == 'cadência': ev('fx', T0, S.impacto, 1.0); ev('tp', T0, S.timpano, 43, 0.9)
    if s == 'moderato':
        for n_ in (309, 310, 311, 312): ev('fx', G[n_][1][0], S.impacto, 0.7); ev('tp', G[n_][1][0], S.timpano, 43, 0.9)
        rufo(G[311][1][0], T1, 1.0); ev('sir', G[310][1][0], sirene, T1 - G[310][1][0], 50, 1.0); REWIND.append(T1)
    if s == 'larghetto 2': ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 0.8)
    if s == 'adagio':
        for n_ in (350, 351, 352): ev('tp', G[n_][1][0], S.timpano, 43, 1.0)
        tf = G[353][1][-2]; ev('pratos', tf, S.prato, 1.0); ev('fx', tf, S.impacto, 1.0); ev('tp', tf, S.timpano, 43, 1.0)
        for m in (31, 43): ev('sub', tf, reese, m, 6.0, 0.9)
        for m in (55, 62, 67, 70, 74, 79): ev('pad', tf, S.nota_pad, m, 6.0, 0.6, 0.05, 3.0)
    if z in FIT: FITAS.append(T1)
KICKS.sort()
DUR = SECS[-1][4] + 8.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for a, z, s, T0, T1, G in SECS: print(f'  {int(T0 // 60)}:{T0 % 60:04.1f}  c. {a}–{z} {s}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação, render, mix
NA = int(DUR * SR) + SR; TT = np.arange(NA) / SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
C_ACID += [(DUR, 3500)]
MUDO = np.ones(NA, dtype=np.float32)
for a, b in SIL:
    i0, i1 = int(a * SR), int(b * SR); MUDO[i0:i0 + 300] = np.linspace(1, 0, 300); MUDO[i0 + 300:i1] = 0
SX = {s: (T0, T1) for a, z, s, T0, T1, G in SECS}
def deg(s, v0, v1=None): return [(SX[s][0], v0), (SX[s][1] - 0.01, v1 if v1 is not None else v0)]
VP = (deg('intro', 0.8) + deg('larghetto', 0.8, 0.85) + deg('galope', 0.85, 0.9) + deg('subida', 0.82, 0.92)
      + deg('groove', 0.85, 0.95) + deg('build', 0.78, 0.9) + deg('DROP 1', 1.0) + deg('grave 1', 0.62) + deg('DROP 2', 1.0)
      + deg('grave 2', 0.62) + deg('DROP 3', 1.0) + deg('grave 3', 0.6, 0.95) + deg('DROP 4', 1.0) + deg('rit', 1.0)
      + deg('cadência', 0.7) + deg('moderato', 0.7, 1.0) + deg('DROP FINAL', 1.0) + deg('larghetto 2', 0.7)
      + deg('adagio', 0.85) + [(DUR, 0.85)])
MUDO *= np.interp(TT, *zip(*VP)).astype(np.float32)
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        y = np.asarray(fn(*args), dtype=np.float32)
        if y.ndim == 2: i = int(t0 * SR); k = min(len(y), NA - i); x[i:i + k] += y[:k] * g
        else: S.somar(x, y, t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def sc(x, prof, solta=0.12): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db)); x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
B = 60 / 145
print('faixas…', flush=True)
entra(sc(S.delay_pingpong(render('violino'), B * 3 / 4, 0.22, corte=4000), 0.15), -15, 0.45)
entra(S.delay_pingpong(render('violinod'), 60 / 70 * 3 / 4, 0.5, 8, corte=3500), -16, 0.6)
entra(sc(render('violino2'), 0.15), -22, 0.45)
entra(sc(S.hp(render('demo'), 150), 0.35), -21, 0.2)
entra(sc(S.hp(render('hoover'), 120), 0.4), -23, 0.3)
entra(sc(S.delay_pingpong(render('scratch'), B / 2, 0.3, 3, corte=5000), 0.2), -18, 0.2)
entra(sc(S.lp_var(render('acid'), curva(C_ACID), q=1.8), 0.45), -20, 0.12)
entra(sc(S.delay_pingpong(S.hp(render('pluck'), 200), B * 3 / 4, 0.35, corte=4500), 0.35), -22, 0.4)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.45), -25, 0.7)
entra(sc(S.hp(render('stab'), 200), 0.3), -24, 0.25)
entra(sc(render('pad'), 0.3), -22, 0.6)
entra(sc(render('reese'), 0.5, 0.1), -21, 0.2)
entra(render('sub'), -22, 0.2)
entra(sc(S.lp(render('baixo'), 1800), 0.9, 0.09), -17)
entra(render('bumbo'), -14)
entra(S.lp(render('bumbof'), 300), -18)
entra(render('tp'), -18, 0.5)
entra(render('palma'), -22, 0.25)
entra(render('chimbal'), -28)
entra(render('aberto'), -26, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -24, 0.2)
entra(render('sir'), -21, 0.3)
entra(S.lp(render('fx'), 9000), -23, 0.25)
print('DJ: tape stop, rewind…', flush=True)
for T in FITAS:                               # tape stop: o último 1,1 s desacelera até parar
    i0, i1 = int((T - 1.1) * SR), int(T * SR)
    for buf in (mix, envio): buf[i0:i1] = S.fita_parando(buf[i0:i1].astype(np.float64), (i1 - i0) / SR)
for T in REWIND:                              # rewind: a música volta pra trás acelerando (no silêncio antes do drop)
    w = int(1.3 * SR); i0 = int(T * SR)
    pos = i0 - np.cumsum(np.geomspace(1.0, 7.0, w)); pos = np.clip(pos, 0, None)
    for c in range(2):
        mix[i0:i0 + w, c] = np.interp(pos, np.arange(i0), mix[:i0, c]) * np.linspace(1, 0, w) ** 0.7
print('sala…', flush=True)
entra(S.reverb(envio, seg=5.0, escuro=6500, pre=0.04) * MUDO[:, None], -18); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for a, z, s, T0, T1, G in SECS: print(f'  c. {a:3d}–{z:3d} {s:12s} {db(T0 + 0.02, T1 - 0.02):6.1f} dB')
