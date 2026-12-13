"""Passa o Beat - Tchaikovsky — Tchaikovsky, O Quebra-Nozes, Grand Pas de Deux (Andante maestoso), como EPIC UPLIFTING TRANCE.
Dados: dados/notas.json = a leitura da redução pra piano de Gilad Arnon (Retronator, "Grand Pas de 16 Bits"), 74 c., 4/4.
♩ 66 da partitura → 132 bpm na pista: 1 semínima = 2 batidas, 1 compasso do Tchaikovsky = 2 compassos da pista.
As sextinas da harpa viram tercinas da pista → o baixo galopa em tercinas enquanto a harpa toca (c. 1–24).
  c. 1–4 harpa filtrada + bumbo abafado → c. 5–11 groove galopando → c. 12–24 o tema (pluck + piano), tudo subindo →
  c. 25–37 breakdown (piano, cordas, pad; sem bumbo) → c. 38–40 build (as tercinas em oitavas, rufo, riser) → silêncio →
  DROP 1 c. 41–57 (a escala descendente em supersaw; c. 46 = a cadência da harpa, respiro) → DROP 2 c. 58–65 (o fff
  de acordes: metais, coro, lead em 8ªs) → c. 66–67 a subida cromática (rufo) → c. 68–72 o final (Sol–Lá–Si–Ré–Sol
  subindo) → c. 73–74 os acordes de Sol maior.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict, Counter
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S

D = json.load(open(AQUI / 'dados/notas.json'))
P = {p['nome']: p['notas'] for p in D['pautas']}
BPM = 132; PB = 60 / BPM; Q = 2 * PB; SEMI = PB / 4; TER = PB / 3
X_SIL = 40 * 4                                       # 1 batida de silêncio antes do c. 41
def T(x): return x * Q + (PB if x >= X_SIL - 1e-9 else 0.0)        # x = semínimas desde o c. 1
def TB(n, b=0.0): return T((n - 1) * 4 + b)

# ---------------------------------------------------------------- leitura
NOTAS = []                                           # (x, d, m, mão)
for nome, mao in (('Piano D', 'D'), ('Piano E', 'E')):
    for n, t, d, ms, liga, ex in P[nome]:
        for m in ms: NOTAS.append(((n - 1) * 4 + t, d, m, mao))
NOTAS.sort()
def bar(x): return int(x // 4) + 1
HARPA = [(x, d, m) for x, d, m, h in NOTAS if d < 0.24 and m >= 43]
por = defaultdict(list)
for x, d, m, h in NOTAS:
    if h == 'D' and d >= 0.24 and m >= 60: por[round(x, 3)].append((m, d))
MEL = []
for x in sorted(por):
    m, d = max(por[x]); MEL.append([x, d, m])
for a, b in zip(MEL, MEL[1:]): a[1] = min(a[1], b[0] - a[0])
def mel(n0, n1): return [(x, d, m) for x, d, m in MEL if n0 <= bar(x) <= n1]
def harmonia(n, h):
    """(baixo, classes) do meio compasso: baixo = a nota mais grave da m.e.; classes por peso (duração)"""
    x0 = (n - 1) * 4 + 2 * h; x1 = x0 + 2
    soa = [(x, d, m, mao) for x, d, m, mao in NOTAS if x < x1 and x + d > x0]
    esq = [m for x, d, m, mao in soa if mao == 'E' and x >= x0 - 1e-6] or [m for x, d, m, mao in soa if mao == 'E']
    if not soa: return None
    w = Counter()
    for x, d, m, mao in soa: w[m % 12] += min(x + d, x1) - max(x, x0)
    b = min(esq) if esq else min(m for x, d, m, mao in soa)
    pcs = [p for p, _ in w.most_common(4)]
    if b % 12 in pcs: pcs.remove(b % 12)
    return b, [b % 12] + pcs[:3]
H = {}
for n in range(1, 75):
    for h in (0, 1): H[n, h] = harmonia(n, h) or H.get((n, 0) if h else (n - 1, 1))
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(pcs, lo=57): return sorted(em(p, lo) for p in pcs)

RNG = np.random.default_rng(66)
def piano(m, dur, vel=1.0):
    f = S.mtof(m); tau = float(np.clip(2.6 * (261 / f) ** 0.6, 0.35, 6)); rel = 0.18
    n = int((min(dur, tau * 2.5) + rel) * S.SR); tt = np.arange(n) / S.SR; s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 12000: break
        s += (1 / k ** 1.1) * (0.6 + 0.4 * vel) * (np.sin(2 * np.pi * fk * tt) + np.sin(2 * np.pi * fk * 1.0015 * tt)) * np.exp(-tt * k ** 0.6 / tau)
    s += 0.15 * S.lp(RNG.standard_normal(n), 2500) * np.exp(-tt / 0.01)
    env = np.minimum(1, tt / 0.003) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / (rel / 3)))
    return np.tanh(0.6 * s * env) * vel
def harpa(m, vel=1.0):
    """harpa: pluck com corpo (parcial 2 e 3) e decaimento longo"""
    n = int(1.4 * S.SR); tt = np.arange(n) / S.SR; f = S.mtof(m)
    s = sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * k / dec) for k, a, dec in ((1, 1.0, 0.9), (2, 0.35, 0.5), (3, 0.12, 0.35)))
    return s * np.minimum(1, tt / 0.002) * vel

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; DROPS = []
SECOES = [(1, 4, 'intro'), (5, 11, 'galope'), (12, 24, 'tema'), (25, 37, 'breakdown'), (38, 40, 'build'),
          (41, 45, 'DROP 1'), (46, 46, 'cadência'), (47, 57, 'DROP 1'), (58, 65, 'DROP 2'), (66, 67, 'subida'),
          (68, 72, 'final'), (73, 74, 'acordes')]
SEC = {n: s for a, z, s in SECOES for n in range(a, z + 1)}
DROP = ('DROP 1', 'DROP 2', 'final')

for x, d, m in HARPA:                                    # a harpa (e as cadências) a peça inteira
    n = bar(x); s = SEC[n]
    v = 0.85
    ev('harpa', T(x), harpa, m, v, pan=(m - 66) / 40)

for n in range(1, 75):
    s = SEC[n]; fr = lambda a, z: (n - a) / max(1, z - a)
    for pb in range(8):                                  # 8 batidas da pista por compasso
        x = (n - 1) * 4 + pb / 2; t = T(x); tri = H[n, pb // 4]
        if s == 'intro' and n >= 3: ev('bumbof', t, S.bumbo, 0.6 + 0.3 * (n - 3)); KICKS.append(t)
        if s in ('galope', 'tema') or s in DROP or s == 'subida':
            ev('bumbo', t, S.bumbo_duro if s == 'DROP 2' else S.bumbo, 1.0); KICKS.append(t)
            ev('aberto', t + PB / 2, S.chimbal, True, 0.35 + (0.25 if s != 'galope' else 0.1 * fr(5, 11)), pan=-0.15)
        if s in ('galope', 'tema') and tri:              # baixo galopando em tercinas (como a harpa)
            for j in (1, 2): ev('baixo', t + j * TER, S.nota_baixo, em(tri[0] % 12, 33), TER * 0.8, 0.85 if j == 1 else 0.7)
        if (s in DROP or s == 'subida') and tri:         # no drop: o baixo rolante de 16 avos
            for j in (1, 2, 3): ev('baixo', t + j * SEMI, S.nota_baixo, em(tri[0] % 12, 33), SEMI * 0.8, 1.0)
            for j in range(4): ev('chimbal', t + j * SEMI, S.chimbal, False, 0.45 if j != 2 else 0.8, pan=0.25)
        if s == 'tema':
            for j in (1, 2): ev('chimbal', t + j * TER, S.chimbal, False, 0.3 + 0.3 * fr(12, 24), pan=0.25)
        if (s == 'tema' and n >= 16 or s in DROP) and pb % 2: ev('palma', t, S.palma, 0.9)
        if s == 'build':                                 # o bumbo abafado volta, acelerando
            for j in range(1 if n == 38 else 2 if n == 39 else 4):
                tk = t + j * PB / (1 if n == 38 else 2 if n == 39 else 4); ev('bumbof', tk, S.bumbo, 0.5 + 0.2 * (n - 38))
    for h in (0, 1):                                     # harmonia por meio compasso
        tri = H[n, h]
        if not tri: continue
        t0 = TB(n, 2 * h); dur = TB(n, 2 * h + 2) - t0; vs = [em(tri[1][0], 45)] + voicing(tri[1])
        if s in ('intro', 'galope', 'tema', 'breakdown', 'build', 'cadência', 'acordes'):
            for m in vs: ev('pad', t0, S.nota_pad, m, dur, 0.5 if s == 'intro' else 0.7, 0.4, 1.2)
        if s in DROP or s == 'subida':
            for m in vs + [vs[-1] + 12]: ev('gate', t0, S.nota_pad, m, dur * 0.99, 0.85, 0.01, 0.15)
            notas = voicing(tri[1][:4], 64); notas = notas + [notas[0] + 12]
            for k in range(16): ev('arp', t0 + k * SEMI, S.nota_pluck, notas[(0, 1, 2, 3, 4, 3, 2, 1)[k % 8] % len(notas)], 0.6, 0.13, pan=0.35 * (1 if k % 2 else -1))
        if s in ('breakdown', 'build', 'DROP 2', 'final'):
            for m in voicing(tri[1][:3], 50): ev('cordas', t0, S.nota_arco, m, dur * 0.98, 0.6)
        if s in ('DROP 2', 'final', 'build'):
            for j, m in enumerate(voicing(tri[1][:3], 64)): ev('coro', t0, S.nota_coro, m, dur * 0.95, 0.5, pan=(j - 1) * 0.45)

# melodia
for x, d, m in MEL:
    n = bar(x); s = SEC[n]; t = T(x); du = max(T(x + d) - t, SEMI)
    if s == 'tema':
        ev('pluck', t, S.nota_pluck, m, 0.8, 0.35); ev('piano', t, piano, m, du, 0.7, pan=0.1)
    elif s in ('breakdown', 'build', 'cadência'):
        ev('piano', t, piano, m, du, 0.8, pan=0.1)
        if s == 'build' or n >= 34: ev('leadf', t, S.nota_lead, m, du * 0.92, 0.7)
    elif s in DROP or s in ('subida', 'acordes'):
        ev('lead', t, S.nota_lead, m, du * 0.92, 1.0); ev('lead', t, S.nota_lead, m - 12, du * 0.92, 0.45)
        if s in ('DROP 2', 'final'): ev('lead', t, S.nota_lead, m + 12, du * 0.92, 0.3, pan=0.2)
for x, d, m, h in NOTAS:                                  # o piano inteiro no breakdown
    if SEC[bar(x)] == 'breakdown' and d >= 0.24 and not (h == 'D' and m >= 60):
        ev('piano', T(x), piano, m, max(T(x + d) - T(x), 0.1), 0.5, pan=(m - 64) / 60)
# metais nos acordes do DROP 2 e no fim
for x, d, m, h in NOTAS:
    n = bar(x)
    if SEC[n] in ('DROP 2', 'acordes') and h == 'D' and d >= 0.45: ev('metais', T(x), S.nota_metais, m - 12, max(T(x + d) - T(x), 0.2), 0.7)

# efeitos: risers, rufos, impactos, pratos
def rufo(t0, t1, v=1.0):
    for i in range(64):
        fr = i / 64; ev('caixa', t0 + fr * (t1 - t0), S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
for n, v in ((5, 0.6), (12, 0.7), (41, 1.0), (47, 0.9), (58, 1.0), (68, 0.9)):
    ev('pratos', TB(n), S.prato, v); ev('fx', TB(n), S.impacto, v)
for n in (16, 20, 24): ev('fx', TB(n - 2), S.subida, TB(n) - TB(n - 2), 0.35); ev('pratos', TB(n), S.prato, 0.45)
for n in (51, 55, 62, 64): ev('pratos', TB(n), S.prato, 0.5)
ev('fx', TB(23), S.subida, TB(25) - TB(23), 0.5)
rufo(TB(38), TB(41) - PB, 1.0)
rufo(TB(46, 1), TB(47), 0.5)
rufo(TB(66), TB(68), 1.0)
ev('fx', TB(25), S.impacto, 0.5)
for n, b in ((73, 0), (73, 2), (74, 0), (74, 2)):        # os acordes finais: bumbo + tímpano + prato
    ev('bumbo', TB(n, b), S.bumbo_duro, 1.0); KICKS.append(TB(n, b)); ev('tp', TB(n, b), S.timpano, 31 if b == 0 or n == 74 else 38, 1.0)
    ev('pratos', TB(n, b), S.prato, 0.8 if (n, b) != (74, 2) else 1.0)
FIM = TB(75)
for m in (43, 55, 59, 62, 67, 71, 74): ev('pad', TB(74, 2), S.nota_pad, m, 4.0, 0.7, 0.05, 3.0)
DROPS = [(TB(41), TB(46)), (TB(47), TB(66)), (TB(68), TB(73))]
KICKS.sort()
DUR = FIM + 7.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for a, z, s in SECOES: print(f'  {int(TB(a) // 60)}:{TB(a) % 60:04.1f}  c. {a}–{z} {s}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação, render, mix
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA) / S.SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
C_HARPA = curva([(0, 500), (TB(5), 1500), (TB(12), 7000), (TB(25), 9000), (DUR, 9000)])
C_PAD = curva([(0, 600), (TB(5), 1500), (TB(12), 3500), (TB(25), 2500), (TB(38), 1500), (TB(41), 6000), (DUR, 6000)])
C_LF = curva([(0, 800), (TB(34), 800), (TB(41) - PB, 9000), (DUR, 9000)])
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=np.float32)
GATE = np.ones(NA, dtype=np.float32)
for a, b in DROPS:
    i0, i1 = int(a * S.SR), int(b * S.SR); x = (TT[i0:i1] - a) / SEMI
    GATE[i0:i1] = PADRAO[x.astype(int) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(np.float32)
MUDO = np.ones(NA, dtype=np.float32)
VOL = np.interp(TT, [TB(25) - 0.3, TB(25), TB(36), TB(38)], [1, 0.72, 0.72, 1]).astype(np.float32)   # breakdown mais baixo
MUDO *= VOL
i0, i1 = int((TB(41) - PB) * S.SR), int(TB(41) * S.SR); MUDO[i0:i0 + 300] = np.linspace(1, 0, 300); MUDO[i0 + 300:i1] = 0
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []): S.somar(x, np.asarray(fn(*args), dtype=np.float32), t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def sc(x, prof, solta=0.16): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db)); x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
entra(sc(S.delay_pingpong(S.lp_var(S.hp(render('harpa'), 150), C_HARPA, q=1.2), PB * 3 / 4, 0.25, corte=5000), 0.25), -15, 0.4)
entra(sc(S.lp_var(render('pad'), C_PAD, q=0.9), 0.7), -22, 0.5)
entra(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], -19, 0.35)
entra(sc(S.delay_pingpong(S.hp(render('arp'), 300), PB * 3 / 4, 0.3, corte=4000), 0.5), -24, 0.3)
entra(render('piano'), -19, 0.55)
entra(sc(S.delay_pingpong(S.hp(render('pluck'), 200), PB * 3 / 4, 0.35, corte=4500), 0.35), -20, 0.4)
entra(S.hp(render('cordas'), 80), -22, 0.6)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.4), -24, 0.7)
entra(sc(S.hp(render('metais'), 120), 0.3), -21, 0.4)
entra(sc(S.delay_pingpong(S.hp(render('lead'), 250), PB * 3 / 4, 0.3, corte=4500), 0.4), -16, 0.45)
entra(sc(S.lp_var(S.hp(render('leadf'), 250), C_LF, q=1.3), 0.3), -20, 0.5)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.12), -18)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 260), -19)
entra(render('tp'), -18, 0.4)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -25, 0.2)
entra(S.lp(render('fx'), 9000), -24, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=4.0, escuro=7000, pre=0.03) * MUDO[:, None], -19); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for a, z, s in SECOES: print(f'  c. {a:2d}–{z:2d} {s:12s} {db(TB(a) + 0.02, TB(z + 1) - 0.02):6.1f} dB')
