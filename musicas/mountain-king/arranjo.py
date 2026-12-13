"""In the Hall of the Beat King — In the Hall of the Mountain King (Grieg, Peer Gynt, Op. 46 nº 4) como ELETRÔNICO QUE ACELERA: começa arrastado
a 70 bpm e vai acelerando sem parar até 180 — o "sempre più animato" do Grieg, só que muito mais.
Dados: dados/notas.json = a versão para piano do próprio Grieg (Mutopia #1888), lida no Retronator, 88 c. 4/4.
Forma (com um remix no meio: o tema alto vira breakdown + build e entra um 2º drop):
  c. 1 fermata (drone) → c. 2–17 pp: o tema no acid grave, pulso abafado (70→84) → c. 18–33 pizzicato: bumbo,
  pluck, baixo (84→102) → c. 34–49 crescendo: lead com filtro abrindo, rufo (102→128) → silêncio →
  DROP 1 c. 50–73 (hoover + supersaw, a escala descendente no baixo, stabs de rave; 132→150) →
  breakdown c. 34–41 (pad, coro, pluck; 150) → build c. 42–49 (sirene; 150→155) → silêncio →
  DROP 2 c. 50–73 (+ acid, bumbo de rave; 155→170) → c. 74–85 os golpes (sfz com silêncio; 170→178) →
  c. 86–87 o trêmulo (rufo) → c. 88 o golpe final.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict, Counter
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
RNG = np.random.default_rng(46)

D = json.load(open(AQUI / 'dados/notas.json'))
P = {p['nome']: p['notas'] for p in D['pautas']}
POR_BAR = defaultdict(list)                     # n → [(t, d, m, pauta)]
for nome in P:
    for n, t, d, ms, liga, ex in P[nome]:
        for m in ms: POR_BAR[n].append((t, d, m, nome))
def melodia(n):
    """a voz de cima da m.d.: a nota mais aguda de cada ataque (apojaturas incluídas)"""
    por = defaultdict(list)
    for t, d, m, p in POR_BAR[n]:
        if p == 'Piano D': por[round(t, 3)].append((m, d))
    return [(t, max(por[t])[1], max(por[t])[0]) for t in sorted(por)]
def esquerda(n):
    por = defaultdict(list)
    for t, d, m, p in POR_BAR[n]:
        if p == 'Piano E': por[round(t, 3)].append((m, d))
    return [(t, max(d for m, d in por[t]), sorted(m for m, d in por[t])) for t in sorted(por)]
def harmonia(n, j):
    """(baixo, classes) do tempo j do c. n"""
    soa = [(t, d, m, p) for t, d, m, p in POR_BAR[n] if t < j + 1 and t + d > j]
    if not soa: return None
    w = Counter()
    for t, d, m, p in soa: w[m % 12] += min(t + d, j + 1) - max(t, j)
    esq = [m for t, d, m, p in soa if p == 'Piano E']
    b = min(esq) if esq else min(m for t, d, m, p in soa)
    pcs = [p for p, _ in w.most_common(4) if p != b % 12]
    return b, [b % 12] + pcs[:3]
H = {}
ult = None
for n in range(1, 89):
    for j in range(4):
        h = harmonia(n, j); H[n, j] = h or ult; ult = H[n, j]
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(pcs, lo=55): return sorted(em(p, lo) for p in pcs)

exec(open(AQUI / 'rave.py').read())              # hoover, stab, sirene, bumbo_rave (os da God-Shattering v2)

# ---------------------------------------------------------------- o mapa de tempo (acelerando)
ORDEM = [(1, 1, 'fermata', 66, 66), (2, 17, 'pp', 70, 84), (18, 33, 'pizz', 84, 102), (34, 49, 'cresc', 102, 128),
         (50, 73, 'DROP 1', 132, 150), (34, 41, 'breakdown', 150, 150), (42, 49, 'build', 150, 155),
         (50, 73, 'DROP 2', 155, 170), (74, 85, 'golpes', 170, 178), (86, 87, 'trêmulo', 178, 180), (88, 88, 'fim', 180, 180)]
SIL_DEPOIS = {'cresc', 'build'}                  # 1 tempo de silêncio antes de cada drop
TEMPOS = []                                      # por seção: {n: [t de cada tempo + fim]}
SECS = []; SIL = []; cur = 0.0
for a, z, s, b0, b1 in ORDEM:
    nb = (z - a + 1) * 4; grade = {}; t0 = cur
    for i, n in enumerate(range(a, z + 1)):
        ts = []
        for j in range(4):
            k = i * 4 + j; bpm = b0 + (b1 - b0) * k / max(nb - 1, 1)
            dur = 60 / bpm * (2.0 if s == 'fermata' else 1.0)
            ts.append(cur); cur += dur
        grade[n] = ts + [cur]
    SECS.append((a, z, s, t0, cur, grade))
    if s in SIL_DEPOIS: sp = 60 / b1; SIL.append((cur, cur + sp)); cur += sp
def tempo(grade, n, t):
    j = min(int(t), 3); ts = grade[n]; return ts[j] + (t - j) * (ts[j + 1] - ts[j])

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; GATE_JAN = []; C_LF = [(0, 500)]; C_ACID = [(0, 350)]
def kick(t, fn=S.bumbo, v=1.0, faixa='bumbo'): ev(faixa, t, fn, v); KICKS.append(t)
def rufo(t0, t1, v=1.0, n=64):
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
def grito(m, vel):
    return hoover(m, 0.07, vel, sobe=3.0)

for a, z, s, T0, T1, G in SECS:
    drop = s.startswith('DROP')
    for n in range(a, z + 1):
        ts = G[n]; fr_s = (n - a) / max(1, z - a)
        for j in range(4):
            tb = ts[j]; dt = ts[j + 1] - tb; h = H[n, j]
            # --- bateria
            if s == 'pp':
                if n >= 10 or j in (0, 2): kick(tb, S.bumbo, 0.5 + 0.3 * fr_s, 'bumbof')
                if n >= 10: ev('chimbal', tb + dt / 2, S.chimbal, False, 0.25 + 0.2 * fr_s, pan=0.3)
            elif s in ('pizz', 'cresc'):
                kick(tb, S.bumbo, 0.9)
                ev('aberto', tb + dt / 2, S.chimbal, True, 0.4 + 0.2 * fr_s, pan=-0.15)
                if (s == 'cresc' or n >= 26) and j % 2: ev('palma', tb, S.palma, 0.8)
                if s == 'cresc':
                    for q in range(4): ev('chimbal', tb + q * dt / 4, S.chimbal, False, 0.3 + (0.3 if q == 2 else 0), pan=0.25)
            elif drop:
                kick(tb, bumbo_rave if s == 'DROP 2' else S.bumbo_duro, 1.0)
                ev('aberto', tb + dt / 2, S.chimbal, True, 0.65, pan=-0.15)
                for q in range(4): ev('chimbal', tb + q * dt / 4, S.chimbal, False, 0.45 + (0.35 if q == 2 else 0), pan=0.25)
                if j % 2: ev('palma', tb, S.palma, 1.0)
                if (n - 50) % 8 == 0 and j == 0: ev('pratos', tb, S.prato, 0.75)
            elif s == 'build':
                k = 1 if n < 44 else 2 if n < 47 else 4
                for q in range(k): kick(tb + q * dt / k, S.bumbo, 0.5 + 0.5 * fr_s, 'bumbof')
            # --- baixo
            if h and s in ('pizz', 'cresc') + ('DROP 1', 'DROP 2'):
                r = em(h[0] % 12, 33)
                for q in (1, 2, 3): ev('baixo', tb + q * dt / 4, S.nota_baixo, r, dt / 4 * 0.8, 0.9)
            if s == 'DROP 2' and h:                   # acid de 16 avos no 2º drop
                r = em(h[0] % 12, 45)
                for q in range(4): ev('acid', tb + q * dt / 4, S.nota_acid, r + (12 if q == 2 else 0), dt / 4 * 0.7, 0.8, q == 0, 900)
            # --- harmonia
            if h and (drop or s in ('breakdown', 'build')) and j % 2 == 0:
                vs = voicing(h[1][:3], 55); d2 = ts[j + 2] - tb
                if drop:
                    for m in vs + [vs[-1] + 12, em(h[1][0], 43)]: ev('gate', tb, S.nota_pad, m, d2 * 0.99, 0.85, 0.01, 0.15)
                    GATE_JAN.append((tb, ts[j + 2]))
                else:
                    for m in vs + [em(h[1][0], 43)]: ev('pad', tb, S.nota_pad, m, d2, 0.7, 0.3, 1.2)
                    for i_, m in enumerate(voicing(h[1][:3], 62)): ev('coro', tb, S.nota_coro, m, d2 * 0.95, 0.5, pan=(i_ - 1) * 0.45)
            if h and drop:                            # stabs de rave nos contratempos
                ev('stab', tb + dt / 2, stab, voicing(h[1][:3], 62), 0.7, min(0.14, dt * 0.3))
            if h and s in ('pp', 'fermata') and j == 0:
                for m in (em(h[1][0], 30), em(h[1][0], 42)): ev('pad', tb, S.nota_pad, m, ts[-1] - tb, 0.5, 1.0, 2.0)
        # --- a mão esquerda (pizzicato do Grieg) nas seções calmas
        if s in ('pp', 'pizz'):
            for t, d, ms in esquerda(n):
                for m in ms[-2:]: ev('pizz', tempo(G, n, t), S.nota_pluck, m + 12, 0.55, 0.12, pan=-0.2)
        # --- melodia
        for t, d, m in melodia(n):
            ta = tempo(G, n, t); du = max(tempo(G, n, min(t + d, 4.0)) - ta, 0.05)
            if d < 0.1:                             # apojatura: o grito
                ev('grito', ta, grito, m - 12, 0.9); continue
            if s in ('fermata',):
                ev('pad', ta, S.nota_pad, m, du, 0.6, 1.5, 2.5)
            elif s == 'pp':
                ev('acid', ta, S.nota_acid, m + 12, du * 0.8, 1.0, t == int(t), 450)
                ev('sub', ta, S.nota_baixo, m, du * 0.9, 0.8)
            elif s == 'pizz':
                mm = m + 24 if m < 48 else m + 12
                ev('pluck', ta, S.nota_pluck, mm, 0.9, 0.18)
                ev('acid', ta, S.nota_acid, mm - 12, du * 0.8, 0.9, t == int(t), 700)
            elif s == 'cresc' or s == 'build':
                mm = m - 12 if m >= 72 else m
                ev('leadf', ta, S.nota_lead, mm, du * 0.9, 0.9); ev('leadf', ta, S.nota_lead, mm - 12, du * 0.9, 0.5)
            elif s == 'breakdown':
                ev('pluck', ta, S.nota_pluck, m - 12, 0.8, 0.3); ev('piano', ta, S.nota_pluck, m, 0.4, 0.5)
            elif drop or s in ('golpes', 'fim'):
                mm = m - 12 if m >= 78 else m
                ev('lead', ta, S.nota_lead, mm, du * 0.9, 1.0); ev('lead', ta, S.nota_lead, mm - 12, du * 0.9, 0.5)
                ev('hoover', ta, hoover, mm - 12, du * 0.9, 0.8)
        # --- golpes: os acordes sfz com silêncio entre eles
        if s in ('golpes', 'fim', 'trêmulo'):
            for t, d, ms in esquerda(n):
                ta = tempo(G, n, t); dt = tempo(G, n, min(t + 1, 4)) - ta
                if s == 'trêmulo':
                    ev('baixo', ta, S.nota_baixo, em(ms[0] % 12, 35), dt * 0.9, 1.0); continue
                kick(ta, bumbo_rave, 1.0)
                if len(ms) >= 3: ev('stab', ta, stab, voicing({m % 12 for m in ms}, 62), 1.0, 0.3)
                else:
                    ev('tp', ta, S.timpano, em(ms[0] % 12, 35), 1.0); ev('fx', ta, S.impacto, 0.7)
                    ev('sub', ta, S.nota_baixo, em(ms[0] % 12, 23), dt * 0.95, 1.0)
                if s == 'golpes' and n in (76, 77, 80, 81, 84, 85):
                    ev('aberto', ta + dt / 2, S.chimbal, True, 0.7, pan=-0.15)
                    for q in (1, 2, 3): ev('baixo', ta + q * dt / 4, S.nota_baixo, em(ms[0] % 12, 33), dt / 4 * 0.8, 1.0)
                    if t % 2: ev('palma', ta, S.palma, 1.0)
    # --- efeitos por seção
    if s == 'fermata': ev('fx', T0, S.impacto, 1.0); ev('tp', T0, S.timpano, 42, 1.0); ev('fx', T0 + 0.5, S.subida, T1 - T0, 0.4)
    if s == 'pizz': ev('pratos', T0, S.prato, 0.5)
    if s == 'cresc':
        C_LF += [(T0, 500), (T1, 9000)]; rufo(G[46][0], T1, 1.0); ev('sir', G[46][0], sirene, T1 - G[46][0], 50, 0.8)
    if s == 'build':
        C_LF += [(T0, 600), (T1, 10000)]; rufo(G[46][0], T1, 1.0); ev('sir', G[44][0], sirene, T1 - G[44][0], 47, 1.0)
    if drop: ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 1.0); C_ACID += [(T0, 600), (T1, 4000)]
    if s == 'breakdown': ev('fx', T0, S.impacto, 0.6); ev('pratos', T0, S.prato, 0.6); ev('fx', G[38][0], S.subida, T1 - G[38][0], 0.5)
    if s == 'trêmulo': rufo(T0, T1, 1.0, 48); ev('sir', T0, sirene, T1 - T0, 52, 1.0)
    if s == 'fim':
        ev('pratos', T0, S.prato, 1.0)
        for m in (35, 47, 54, 59, 62, 66, 71): ev('pad', G[88][1], S.nota_pad, m, 3.0, 0.8, 0.02, 3.5)
        for m in (59, 62, 66): ev('metais', G[88][1], S.nota_metais, m, 2.0, 0.9)
KICKS.sort()
DUR = SECS[-1][4] + 7.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for a, z, s, T0, T1, G in SECS: print(f'  {int(T0 // 60)}:{T0 % 60:04.1f}  c. {a}–{z} {s}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação, render, mix
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA) / S.SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
C_LF += [(DUR, 10000)]; C_ACID += [(DUR, 4000)]
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=np.float32)
GATE = np.ones(NA, dtype=np.float32)
for k, (a, b) in enumerate(GATE_JAN):          # 2 tempos por janela = 8 semicolcheias
    i0, i1 = int(a * S.SR), int(b * S.SR); x = (TT[i0:i1] - a) / (b - a) * 8
    GATE[i0:i1] = PADRAO[(x.astype(int) + 8 * (k % 2)) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(np.float32)
MUDO = np.ones(NA, dtype=np.float32)
for a, b in SIL:
    i0, i1 = int(a * S.SR), int(b * S.SR); MUDO[i0:i0 + 300] = np.linspace(1, 0, 300); MUDO[i0 + 300:i1] = 0
SX = {s: (T0, T1) for a, z, s, T0, T1, G in SECS}
VP = [(0, 0.5), (SX['pizz'][0], 0.7), (SX['cresc'][0], 0.85), (SX['cresc'][1], 1.0), (SX['breakdown'][0] - 0.01, 1.0),
      (SX['breakdown'][0], 0.6), (SX['breakdown'][1], 0.65), (SX['build'][1], 1.0), (DUR, 1.0)]
MUDO *= np.interp(TT, *zip(*VP)).astype(np.float32)    # o começo escuro e baixo, crescendo junto com o andamento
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
def sc(x, prof, solta=0.14): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db)); x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
entra(sc(S.lp_var(render('acid'), curva(C_ACID), q=1.6), 0.4), -19, 0.15)
entra(sc(S.lp(render('sub'), 400), 0.5), -18)
entra(sc(S.delay_pingpong(S.hp(render('pizz'), 150), 0.33, 0.3, corte=3000), 0.4), -22, 0.4)
entra(sc(S.delay_pingpong(S.hp(render('pluck'), 200), 0.33, 0.35, corte=4500), 0.35), -18, 0.4)
entra(render('piano'), -24, 0.6)
entra(sc(render('pad'), 0.6), -22, 0.5)
entra(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], -20, 0.35)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.4), -23, 0.7)
entra(sc(S.hp(render('stab'), 200), 0.3), -21, 0.25)
entra(sc(S.lp_var(S.hp(render('leadf'), 200), curva(C_LF), q=1.3), 0.3), -17, 0.4)
entra(sc(S.delay_pingpong(S.hp(render('lead'), 250), 0.25, 0.25, corte=4500), 0.4), -17, 0.35)
entra(sc(S.hp(render('hoover'), 120), 0.4), -19, 0.3)
entra(S.hp(render('grito'), 300), -19, 0.4)
entra(render('metais'), -19, 0.5)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.1), -18)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 300), -18)
entra(render('tp'), -17, 0.4)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -24, 0.2)
entra(render('sir'), -21, 0.3)
entra(S.lp(render('fx'), 9000), -23, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=3.5, escuro=7000, pre=0.03) * MUDO[:, None], -19); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for a, z, s, T0, T1, G in SECS: print(f'  c. {a:2d}–{z:2d} {s:10s} {db(T0 + 0.02, T1 - 0.02):6.1f} dB')
