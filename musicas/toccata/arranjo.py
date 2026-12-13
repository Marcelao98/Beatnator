"""Toccata e Fuga em Ré menor (Bach, BWV 565) como DARK PSYTRANCE a 145 bpm.
Dados: dados/notas.json = a leitura do Mutopia #1780 (órgão: Manual D, Manual E, Pedal) feita no Retronator, 143 c.
1 semínima = 1 batida. As fermatas e os recitativos ficam livres (órgão sozinho); o resto anda a 145.
  c. 1–3 a abertura crua: só o órgão, lento, com as fermatas → c. 4–11 as corridas (bumbo + baixo galopando em
  tercinas, como as sextinas) → c. 12–21 a figura sobre o Lá (groove psy: baixo de 16 avos, acid) → c. 22–27 os
  arpejos diminutos (build) → c. 28–29 a ponte (órgão + reese) → FUGA: c. 30–51 o tema entrando voz por voz (cada
  voz = uma camada nova) → silêncio → DROP 1 c. 52–73 (o tema no PEDAL = reese) → breakdown c. 74–81 (o episódio
  só na m.e.) → build c. 82–86 → silêncio → DROP 2 c. 87–109 (o pedal de novo) → c. 110 o pedal sozinho → DROP 3
  c. 111–129 → c. 130–132 Adagissimo/recitativo (órgão) → c. 133–140 Presto (drop final) → c. 141–143 Molto adagio.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict, Counter
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
RNG = np.random.default_rng(565)
exec(open(AQUI.parent / 'mountain-king/rave.py').read())     # hoover, stab, sirene, bumbo_rave

D = json.load(open(AQUI / 'dados/notas.json'))
POR_BAR = defaultdict(list)                  # n → [(t, d, m, pauta)]
for p in D['pautas']:
    for n, t, d, ms, liga, ex in p['notas']:
        for m in ms: POR_BAR[n].append((t, d, m, p['nome']))
def linha(n, pauta):
    """a voz de cima da pauta: a nota mais aguda de cada ataque"""
    por = defaultdict(list)
    for t, d, m, p in POR_BAR[n]:
        if p == pauta: por[round(t, 4)].append((m, d))
    return [(t, max(por[t])[1], max(por[t])[0]) for t in sorted(por)]
def harmonia(n, j):
    soa = [(t, d, m, p) for t, d, m, p in POR_BAR[n] if t < j + 1 and t + d > j]
    if not soa: return None
    w = Counter()
    for t, d, m, p in soa: w[m % 12] += min(t + d, j + 1) - max(t, j)
    b = min(m for t, d, m, p in soa)
    pcs = [p for p, _ in w.most_common(4) if p != b % 12]
    return b, [b % 12] + pcs[:3]
H = {}; ult = (38, [2, 5, 9])
for n in range(1, 144):
    for j in range(4):
        h = harmonia(n, j); H[n, j] = h or ult; ult = H[n, j]
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(pcs, lo=55): return sorted(em(p, lo) for p in pcs)

def orgao(m, dur, vel=1.0):
    """órgão de tubos: registros 16'–8'–4'–2 2/3'–2' (aditivo), coro leve e o 'chiff' do ataque"""
    n = int((dur + 0.35) * S.SR); tt = np.arange(n) / S.SR; f = S.mtof(m); s = np.zeros(n)
    for r, a in ((0.5, 0.45), (1, 1.0), (2, 0.6), (3, 0.3), (4, 0.35), (6, 0.12), (8, 0.15)):
        if f * r > 14000: continue
        s += a * (np.sin(2 * np.pi * f * r * tt) + 0.5 * np.sin(2 * np.pi * f * r * 1.002 * tt + 1.3))
    s += 0.25 * S.bp(RNG.standard_normal(n), f * 2, min(f * 6, 15000)) * np.exp(-tt / 0.04)
    env = np.minimum(1, tt / 0.03) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.08))
    return s * env * vel / 3
def reese(m, dur, vel=1.0):
    """reese: duas serras desafinadas, sub, distorcidas e escuras"""
    n = int((dur + 0.05) * S.SR); f = S.mtof(m)
    x = S.serra(f * 0.993, n) + S.serra(f * 1.007, n) + 0.8 * S.seno(f / 2, n)
    x = S.lp(np.tanh(2.2 * x), 900)
    tt = np.arange(n) / S.SR; env = np.minimum(1, tt / 0.005) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.015))
    return x * env * vel
def bumbo_psy(vel=1.0):
    """bumbo de psytrance: curto, seco, o clique na frente (sobra espaço pro baixo nas 3 semicolcheias)"""
    n = int(0.2 * S.SR); tt = np.arange(n) / S.SR
    f = 52 + 300 * np.exp(-tt / 0.012)
    x = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.exp(-tt / 0.09)
    x += 0.5 * S.hp(RNG.standard_normal(n), 4000) * np.exp(-tt / 0.003)
    return np.tanh(3.0 * x) / np.tanh(3.0) * vel

# ---------------------------------------------------------------- mapa de tempo
#  (1º c., último c., tipo, bpm início, bpm fim)
ORDEM = [(1, 3, 'abertura', 50, 46), (4, 11, 'corridas', 145, 145), (12, 21, 'figura', 145, 145),
         (22, 27, 'arpejos', 145, 145), (28, 29, 'ponte', 120, 100), (30, 51, 'fuga', 145, 145),
         (52, 73, 'DROP 1', 145, 145), (74, 81, 'breakdown', 145, 145), (82, 86, 'build', 145, 145),
         (87, 109, 'DROP 2', 145, 145), (110, 110, 'pedal', 145, 145), (111, 129, 'DROP 3', 145, 145),
         (130, 132, 'recitativo', 62, 55), (133, 140, 'PRESTO', 145, 150), (141, 143, 'molto adagio', 48, 36)]
FERM = {(1, 1): 3.0, (1, 3): 3.5, (2, 1): 3.0, (3, 0): 1.6, (3, 1): 1.8, (3, 3): 1.8, (130, 1): 2.0, (130, 3): 1.6,
        (132, 3): 2.0, (143, 0): 3.0}
SIL_DEPOIS = {29, 51, 86, 132}
SECS = []; SIL = []; cur = 0.0
for a, z, s, b0, b1 in ORDEM:
    nb = (z - a + 1) * 4; grade = {}; t0 = cur
    for i, n in enumerate(range(a, z + 1)):
        ts = []
        for j in range(4):
            k = i * 4 + j; bpm = b0 + (b1 - b0) * k / max(nb - 1, 1)
            ts.append(cur); cur += 60 / bpm * FERM.get((n, j), 1.0)
        grade[n] = ts + [cur]
    SECS.append((a, z, s, t0, cur, grade))
    if z in SIL_DEPOIS: sp = 60 / b1; SIL.append((cur, cur + sp)); cur += sp
def tempo(G, n, t):
    j = min(int(t), 3); ts = G[n]; return ts[j] + (t - j) * (ts[j + 1] - ts[j])

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; C_ACID = [(0, 400)]; C_ORG = [(0, 12000)]
def kick(t, v=1.0, faixa='bumbo', fn=None): ev(faixa, t, fn or bumbo_psy, v); KICKS.append(t)
def rufo(t0, t1, v=1.0, n=64):
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
LIVRE = ('abertura', 'ponte', 'recitativo', 'molto adagio')
for a, z, s, T0, T1, G in SECS:
    drop = s.startswith('DROP') or s == 'PRESTO'
    for n in range(a, z + 1):
        ts = G[n]; fr_s = (n - a) / max(1, z - a)
        # --- o órgão: a partitura inteira nos trechos livres; nos outros, por baixo
        for t, d, m, p in POR_BAR[n]:
            ta = tempo(G, n, t); du = max(tempo(G, n, min(t + d, 4.0)) - ta, 0.04)
            if s in LIVRE: ev('orgao', ta, orgao, m, du, 1.0, pan=(m - 60) / 50)
            elif s in ('corridas', 'arpejos', 'breakdown') or (drop and p == 'Pedal'):
                ev('orgaob', ta, orgao, m, du, 0.8, pan=(m - 60) / 50)
            if p == 'Pedal' and s not in ('abertura',):
                ev('reese', ta, reese, m - (12 if m >= 40 else 0), du * 0.95, 1.0)
        for j in range(4):
            tb = ts[j]; dt = ts[j + 1] - tb; h = H[n, j]; r = em(h[0] % 12, 33)
            groove = s in ('figura', 'fuga', 'build') or drop or s == 'pedal'
            if s in ('corridas', 'arpejos'):
                kick(tb, 0.9)
                for q in (1, 2): ev('baixo', tb + q * dt / 3, S.nota_baixo, r, dt / 3 * 0.8, 0.9)
                ev('aberto', tb + dt / 2, S.chimbal, True, 0.4 + 0.3 * fr_s * (s == 'arpejos'), pan=-0.15)
            elif groove and not (s == 'build' and n < 84):
                kick(tb, 1.0 if s != 'build' else 0.8)
                if s != 'pedal':
                    for q in (1, 2, 3): ev('baixo', tb + q * dt / 4, S.nota_baixo, r, dt / 4 * 0.75, 1.0 if q != 2 else 0.85)
                if s != 'pedal' and (s != 'fuga' or n >= 33):
                    ev('aberto', tb + dt / 2, S.chimbal, True, 0.55, pan=-0.15)
                if drop or s in ('figura',) or (s == 'fuga' and n >= 36):
                    for q in range(4): ev('chimbal', tb + q * dt / 4, S.chimbal, False, 0.4 + (0.3 if q == 2 else 0), pan=0.25)
                if (drop or (s == 'fuga' and n >= 42) or (s == 'figura' and n >= 16)) and j % 2: ev('palma', tb, S.palma, 0.9)
                if drop and (n - a) % 8 == 0 and j == 0: ev('pratos', tb, S.prato, 0.7)
            elif s == 'build':                         # c. 82–83: bumbo abafado acelerando
                k = 1 if n == 82 else 2
                for q in range(k): kick(tb + q * dt / k, 0.6, 'bumbof', S.bumbo)
            if s == 'breakdown' and j == 0:
                for m in voicing(h[1][:3], 50) + [em(h[1][0], 38)]: ev('pad', tb, S.nota_pad, m, ts[4] - tb, 0.6, 0.5, 1.5)
            if drop and j % 2 == 0:                    # coro escuro segurando a harmonia
                for i_, m in enumerate(voicing(h[1][:3], 57)): ev('coro', tb, S.nota_coro, m, (ts[j + 2] - tb) * 0.95, 0.5, pan=(i_ - 1) * 0.5)
            if drop and j in (1, 3) and n % 2 == 0: ev('stab', tb + dt * 0.75, stab, voicing(h[1][:3], 62), 0.55, 0.08)
        # --- as linhas
        for pauta, papel in (('Manual D', 'md'), ('Manual E', 'me')):
            for t, d, m in linha(n, pauta):
                ta = tempo(G, n, t); du = max(tempo(G, n, min(t + d, 4.0)) - ta, 0.04)
                if s in LIVRE: continue
                if s in ('corridas', 'arpejos'):
                    if papel == 'md': ev('pluck', ta, S.nota_pluck, m + 12, 0.75, 0.12, pan=0.2)
                elif s == 'figura':
                    if papel == 'md': ev('acid', ta, S.nota_acid, m, du * 0.8, 0.95, t % 1 == 0, 1200)
                    else: ev('pluck', ta, S.nota_pluck, m + 12, 0.6, 0.1, pan=-0.25)
                elif s in ('fuga', 'build') or drop or s == 'pedal':
                    faixa = 'acid' if papel == 'me' else 'acid2'
                    ev(faixa, ta, S.nota_acid, m - (12 if m >= 76 else 0), du * 0.85, 0.95, t % 1 == 0, 1000 if papel == 'me' else 1800,
                       pan=-0.15 if papel == 'me' else 0.15)
                    if drop and papel == 'md': ev('lead', ta, S.nota_lead, m, du * 0.9, 0.8)
                    if drop and s == 'PRESTO': ev('hoover', ta, hoover, m - 24, du * 0.9, 0.5)
                elif s == 'breakdown':
                    ev('pluck', ta, S.nota_pluck, m + 12, 0.75, 0.25, pan=0.3 * np.sin(m))
    # --- efeitos por seção
    if s == 'abertura':
        ev('tp', G[1][1], S.timpano, 38, 0.8); ev('tp', G[2][1], S.timpano, 38, 1.0); ev('fx', G[3][0], S.subida, T1 - G[3][0], 0.7)
    if s == 'corridas': ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 0.9)
    if s == 'figura': ev('pratos', T0, S.prato, 0.7); C_ACID += [(T0, 600), (T1, 2500)]
    if s == 'arpejos': rufo(G[25][0], T1, 0.9); ev('sir', G[24][0], sirene, T1 - G[24][0], 47, 0.8)
    if s == 'ponte': ev('fx', T0, S.impacto, 1.0); ev('tp', T0, S.timpano, 38, 1.0)
    if s == 'fuga': C_ACID += [(T0, 400), (G[46][0], 1500), (T1, 5000)]; rufo(G[48][0], T1, 1.0); ev('sir', G[46][0], sirene, T1 - G[46][0], 45, 1.0)
    if drop: ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 1.0); C_ACID += [(T0, 3000), (T1, 4000)]
    if s == 'breakdown': ev('fx', T0, S.impacto, 0.6); C_ACID += [(T0, 700), (T1, 700)]
    if s == 'build': C_ACID += [(T0, 700), (T1, 5000)]; rufo(G[84][0], T1, 1.0); ev('sir', G[83][0], sirene, T1 - G[83][0], 47, 1.0)
    if s == 'pedal': ev('pratos', T0, S.prato, 0.6); rufo(T0, T1, 0.8, 32)
    if s == 'recitativo': ev('fx', T0, S.impacto, 1.0); ev('tp', T0, S.timpano, 37, 1.0); ev('fx', G[132][0], S.subida, T1 - G[132][0], 0.9)
    if s == 'molto adagio':
        for n_ in (141, 142):
            ev('tp', G[n_][0], S.timpano, 38, 1.0); ev('fx', G[n_][0], S.impacto, 0.8)
        ev('pratos', G[143][0], S.prato, 1.0); ev('fx', G[143][0], S.impacto, 1.0); ev('tp', G[143][0], S.timpano, 38, 1.0)
        for m in (26, 38): ev('sub', G[143][0], reese, m, 6.0, 1.0)
        for m in (50, 57, 62, 65, 69, 74): ev('pad', G[143][0], S.nota_pad, m, 6.0, 0.7, 0.05, 3.0)
KICKS.sort()
DUR = SECS[-1][4] + 8.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for a, z, s, T0, T1, G in SECS: print(f'  {int(T0 // 60)}:{T0 % 60:04.1f}  c. {a}–{z} {s}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação, render, mix
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA) / S.SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
C_ACID += [(DUR, 4000)]
MUDO = np.ones(NA, dtype=np.float32)
for a, b in SIL:
    i0, i1 = int(a * S.SR), int(b * S.SR); MUDO[i0:i0 + 300] = np.linspace(1, 0, 300); MUDO[i0 + 300:i1] = 0
SX = {s: (T0, T1) for a, z, s, T0, T1, G in SECS}
VP = [(0, 1.0), (SX['corridas'][0], 0.8), (SX['arpejos'][1], 0.9), (SX['fuga'][0], 0.55), (SX['fuga'][1], 0.9),
      (SX['DROP 1'][0], 1.0), (SX['breakdown'][0] - 0.01, 1.0), (SX['breakdown'][0], 0.6), (SX['build'][0], 0.65),
      (SX['build'][1], 0.95), (SX['DROP 2'][0], 1.0), (SX['recitativo'][0] - 0.01, 1.0), (SX['recitativo'][0], 0.85),
      (SX['recitativo'][1], 0.85), (SX['PRESTO'][0], 1.0), (DUR, 1.0)]
MUDO *= np.interp(TT, *zip(*VP)).astype(np.float32)    # a fuga cresce voz por voz; breakdown mais baixo
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        y = np.asarray(fn(*args), dtype=np.float32)
        if y.ndim == 2: i = int(t0 * S.SR); k = min(len(y), NA - i); x[i:i + k] += y[:k] * g
        else: S.somar(x, y, t0, pan, g)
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
B145 = 60 / 145
print('faixas…', flush=True)
entra(render('orgao'), -16, 0.7)
entra(sc(S.hp(render('orgaob'), 120), 0.5), -25, 0.5)
entra(sc(S.lp_var(render('acid'), curva(C_ACID), q=1.8), 0.4), -19, 0.1)
entra(sc(S.delay_pingpong(S.lp_var(render('acid2'), curva(C_ACID) * 1.3, q=1.6), B145 * 3 / 4, 0.35, corte=4000), 0.4), -20, 0.2)
entra(sc(S.delay_pingpong(S.hp(render('pluck'), 200), B145 * 3 / 4, 0.35, corte=4500), 0.35), -20, 0.4)
entra(sc(S.delay_pingpong(S.hp(render('lead'), 250), B145 * 3 / 4, 0.25, corte=4500), 0.4), -21, 0.35)
entra(sc(S.hp(render('hoover'), 120), 0.4), -22, 0.3)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.45), -25, 0.7)
entra(sc(S.hp(render('stab'), 200), 0.3), -24, 0.25)
entra(sc(render('pad'), 0.3), -22, 0.6)
entra(sc(render('reese'), 0.6, 0.1), -19, 0.1)
entra(sc(S.lp(render('baixo'), 1800), 0.9, 0.09), -17)
entra(render('bumbo'), -14)
entra(S.lp(render('bumbof'), 300), -18)
entra(render('sub'), -17, 0.3)
entra(render('tp'), -17, 0.5)
entra(render('palma'), -22, 0.25)
entra(render('chimbal'), -28)
entra(render('aberto'), -26, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -24, 0.2)
entra(render('sir'), -21, 0.3)
entra(S.lp(render('fx'), 9000), -23, 0.25)
print('sala…', flush=True)
entra(S.reverb(envio, seg=5.0, escuro=6500, pre=0.04) * MUDO[:, None], -18); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for a, z, s, T0, T1, G in SECS: print(f'  c. {a:3d}–{z:3d} {s:12s} {db(T0 + 0.02, T1 - 0.02):6.1f} dB')
