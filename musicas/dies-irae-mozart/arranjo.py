"""Dies irae (Mozart, Requiem K. 626) como TRANCE ESCURO E PESADO, com o coro de verdade: a gravação do Abbado
(Berliner Philharmoniker + Coro da Rádio Sueca, Salzburgo, 1999), separada com demucs (preparar.sh).
Forma da Lacrimosa – Eclipse (temas viram loops, o coro canta de verdade nos breakdowns, 1 tempo de silêncio antes do
drop), mas com peso: o Dies irae é fúria. O coro NUNCA é esticado: quando ele canta, a pista segue a grade da gravação
(dados/batidas.json, batidas.py; o maestro anda entre 140 e 147 bpm); nos trechos só de pista, andamento fixo.
O tremolo dos violinos (a mesma nota repetida em semicolcheias) é o riff: Vln1 da partitura num pluck com filtro.
Harmonia, baixo, riff e tema (soprano c. 1–8) lidos de dados/notas.json (a grade conferida do Mega Irae, Retronator).
Linha do tempo (R = batida da gravação; c. n começa em R = 4(n−1)):
  intro (64 bat., 144)  → groove (64)  → BREAKDOWN 1 = R 0–32 (c. 1–8, "Dies irae… teste David cum Sibylla")
  → BUILD 1 = R 32–76 (c. 9–19, "Quantus tremor… cuncta stricte discussurus") → silêncio (R 75)
  → DROP 1 (64 bat., 146: o tema no lead, golpes "Di-es i-rae" do coro) → respiro (32: o coro picotado)
  → BREAKDOWN 2 = R 84–156 (c. 22–39) → BUILD 2 = R 156–208 (c. 40–52: os baixos perguntam, as vozes respondem)
  → silêncio R 206–208 com o coro sozinho ("cunc-") → DROP 2 = R 208–272 (c. 53–68, o coro por cima do drop)
  → DROP 2b (64 bat., 148, só pista) → outro (64) → o último "Dies irae" do coro, sozinho, e um Ré menor.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
SR = S.SR; RNG = np.random.default_rng(1791); F32 = np.float32
AFIN = 0.06                                                          # a orquestra do Abbado: ~+6 cents (estimate_tuning)
_mtof = S.mtof
S.mtof = lambda m: _mtof(np.asarray(m, dtype=float) + AFIN)

# ---------------------------------------------------------------- a partitura (batidas da partitura = R)
P = {p['nome']: p['notas'] for p in json.load(open(DADOS / 'notas.json'))['pautas']}
NR = 272
def soando(nome, r):
    return [m for c, pos, d, ms, *_ in P[nome] for m in ms if (c - 1) * 4 + pos <= r + 1e-6 < (c - 1) * 4 + pos + d - 1e-6]
BASS = []; CLS = []; V1 = []
for r in range(NR):
    b = soando('Cb', r) or soando('Vc', r) or soando('B', r)
    BASS.append(min(b) % 12 if b else (BASS[-1] if BASS else 2))
    h = np.zeros(12); a = r - r % 2
    for nome in ('S', 'A', 'T', 'B', 'Vln1', 'Vln2', 'Vla', 'Vc'):
        for c, pos, d, ms, *_ in P[nome]:
            t0 = (c - 1) * 4 + pos; o = min(t0 + d, a + 2) - max(t0, a)
            if o > 0:
                for m in ms: h[m % 12] += o * (2 if nome in 'SATB' else 1)
    CLS.append([int(i) for i in np.argsort(-h)[:3]] if h.max() > 0 else CLS[-1])
    for q in range(4):
        v = soando('Vln1', r + q / 4); V1.append(max(v) if v else None)
SOP = [((c - 1) * 4 + pos, d, max(ms)) for c, pos, d, ms, *_ in P['S']]
TEMA = [n for n in SOP if n[0] < 32]                                 # "Dies irae… cum Sibylla", c. 1–8
ATQ_CORO = sorted({(c - 1) * 4 + pos for n in 'SATB' for c, pos, d, ms, lig, *_ in P[n] if not lig})
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- a gravação e a linha do tempo
BAT = np.array(json.load(open(DADOS / 'batidas.json'))['lisa'])
def tr(r): return float(np.interp(r, np.arange(len(BAT)), BAT))      # batida da gravação → segundos na gravação
FORMA = [('intro', 64, 144), ('groove', 64, 144), ('break1', (0, 32)), ('build1', (32, 76)), ('drop1', 64, 146),
         ('respiro', 32, 146), ('break2', (84, 156)), ('build2', (156, 208)), ('drop2', (208, 272)),
         ('drop2b', 64, 148), ('outro', 64, 148)]
TB = [0.0]; SEC = []; RS = []; GRAV = []; SECOES = []                # por batida da faixa: tempo, seção, R, é gravação?
for nome, a, *bpm in FORMA:
    k0 = len(SEC)
    if bpm:
        for i in range(a): SEC.append(nome); RS.append(i % 32); GRAV.append(False); TB.append(TB[-1] + 60 / bpm[0])
    else:
        for r in range(*a): SEC.append(nome); RS.append(r); GRAV.append(True); TB.append(TB[-1] + BAT[r + 1] - BAT[r])
    SECOES.append((nome, k0, len(SEC)))
TB = np.array(TB); K_FIM = len(SEC)
def tb(k): return float(np.interp(k, np.arange(len(TB)), TB))
def K(nome, ponta=0): return next(a if ponta == 0 else b for n, a, b in SECOES if n == nome)
def kr(r): return K('break1') + r if r < 76 else K('break2') + r - 84   # batida da gravação → batida da faixa
PER = 60 / 146
T_FIM = tb(K_FIM); DUR = T_FIM + 12.0
SILS = [(tb(K('drop1') - 1), tb(K('drop1'))), (tb(kr(206)), tb(kr(208)))]
DROPS = ('drop1', 'drop2', 'drop2b')

# ---------------------------------------------------------------- o coro da gravação (picotes colados inteiros)
CORO, sr_c = sf.read(str(DADOS / 'vocals.wav'), dtype='float32'); assert sr_c == SR
def corte(r0, r1, vel=1.0, pre=0.03, solta=0.04):
    """um pedaço do coro entre as batidas r0 e r1 da gravação, sem mexer no tempo nem na altura"""
    i0 = int((tr(r0) - pre) * SR); i1 = int(tr(r1) * SR); y = CORO[i0:i1].copy()
    a = int(pre * SR * 0.6); s = int(solta * SR)
    y[:a] *= np.linspace(0, 1, a, dtype=F32)[:, None]; y[-s:] *= np.linspace(1, 0, s, dtype=F32)[:, None]
    return y * F32(vel)

# ---------------------------------------------------------------- instrumento de fora do motor
def ride(vel=1.0):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt + RNG.random() * 6) for f in (3150, 4370, 5210, 6830)) * 0.15
    s = s * np.exp(-tt / 0.35) + S.hp(RNG.standard_normal(n), 6000) * np.exp(-tt / 0.12) * 0.5
    return s * vel

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; GATE_JAN = []
def kick(t, v=1.0, faixa='bumbo'):
    ev(faixa, t, S.bumbo_duro if faixa == 'bumbod' else S.bumbo, v); KICKS.append(t)
def rufo(k0, k1, v=1.0, n=48):
    t0, t1 = tb(k0), tb(k1)
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
def golpes(k0, v=1.0):
    """"Di! es! i-rae!": as sílabas do c. 1–2 da gravação, cada uma colada no seu tempo da pista"""
    for dk, r0, r1 in ((0, 0, 1), (2, 2, 3), (4, 4, 5), (5, 5, 6.4)): ev('golpe', tb(k0 + dk) - 0.03, corte, r0, r1, v)
def tema(faixa, k0, transp=0, vel=1.0, notas=TEMA, r0=0):
    for t, d, m in notas:
        ta = tb(k0 + t - r0); ev(faixa, ta, S.nota_lead, m + transp, (tb(k0 + t - r0 + d) - ta) * 0.92, vel)
ACID = [0, 0, 12, 0, 0, 12, 0, 7, 0, 0, 12, 0, 12, 0, 7, 12]
for k in range(K_FIM):
    nome = SEC[k]; a, z = K(nome), K(nome, 1); fr = (k - a) / max(1, z - a - 1); i = k - a
    t = tb(k); dt = tb(k + 1) - t; r = RS[k]; baixo, cls = BASS[r], CLS[r]; drop = nome in DROPS
    if any(s0 - 1e-6 <= t < s1 - 1e-6 for s0, s1 in SILS): continue
    j = i % 4
    so_baixos = nome == 'build2' and any(a0 <= r < a0 + 8 for a0 in (158, 174, 190))    # os baixos perguntam sozinhos
    # --- bateria
    if nome == 'intro':
        if i >= 16: kick(t, 0.3 + 0.4 * fr, 'bumbof')
        if i >= 32: ev('chimbal', t + dt / 2, S.chimbal, False, 0.2 + 0.2 * fr, pan=0.3)
    elif nome in ('break1',): pass
    elif nome == 'break2':
        if r >= 120: kick(t, 0.3 + 0.5 * (r - 120) / 36, 'bumbof'); ev('chimbal', t + dt / 2, S.chimbal, False, 0.3, pan=0.3)
    elif nome == 'respiro':
        if i >= 16: kick(t, 0.4 + 0.5 * (i - 16) / 16, 'bumbof')
    elif nome == 'build1':
        kick(t, 0.6 + 0.4 * fr, 'bumbof' if fr < 0.3 else 'bumbo')
        ev('aberto', t + dt / 2, S.chimbal, True, 0.3 + 0.3 * fr, pan=-0.15)
        if fr > 0.8: kick(t + dt / 2, 0.6 + 0.3 * fr)
    elif nome == 'build2':
        if so_baixos: kick(t, 0.6, 'bumbof')
        else:
            kick(t, 0.85 + 0.15 * fr); ev('aberto', t + dt / 2, S.chimbal, True, 0.45, pan=-0.15)
            if j % 2: ev('palma', t, S.palma, 0.8)
            if r >= 202: kick(t + dt / 2, 0.9)
    elif nome == 'outro':
        if i < 32:
            kick(t, 0.95 - 0.3 * i / 32); ev('aberto', t + dt / 2, S.chimbal, True, 0.4, pan=-0.15)
            if j % 2 and i < 16: ev('palma', t, S.palma, 0.7)
        elif i < 48: kick(t, 0.7 - 0.4 * (i - 32) / 16, 'bumbof')
    else:                                                            # groove e drops
        kick(t, 1.0 if drop else 0.85, 'bumbod' if drop else 'bumbo')
        ev('aberto', t + dt / 2, S.chimbal, True, 0.6 if drop else 0.42, pan=-0.15)
        if j % 2: ev('palma', t, S.palma, 1.0 if drop else 0.75)
        if drop or i >= 32:
            for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
        if nome in ('drop2', 'drop2b'): ev('ride', t, ride, 0.5 + (0.2 if j == 0 else 0), pan=0.35)
        if drop and i % 16 == 0: ev('pratos', t, S.prato, 0.8)
        if drop and i % 32 == 0: ev('grancassa', t, S.gran_cassa, 1.0)
    # --- baixo rolante (3 semicolcheias entre os bumbos) e sub
    rola = drop or nome == 'groove' or (nome == 'build1' and fr >= 0.3) or (nome == 'build2' and not so_baixos) \
        or (nome == 'outro' and i < 32) or (nome == 'intro' and i >= 48)
    if rola:
        for q in (1, 2, 3): ev('baixo', t + q * dt / 4, S.nota_baixo, em(baixo, 33), dt / 4 * 0.8, 0.9)
    elif j == 0 or baixo != BASS[RS[k - 1]]:
        ev('sub', t, S.nota_baixo, em(baixo, 26), dt * (4 - j) * 0.98, 0.7)
    # --- acid (só nos drops): semicolcheias no baixo da harmonia
    if drop:
        for q in range(4):
            n = ACID[(j * 4 + q) % 16]
            ev('acid', t + q * dt / 4, S.nota_acid, em(baixo, 38) + n, dt / 4 * 0.85, 0.8, n == 12 or q == 0, 700 + 1500 * fr)
    # --- o riff: o tremolo dos violinos I (semicolcheias da partitura)
    if nome != 'break1' or i >= 16:
        seq = sorted(em(p, 62) for p in cls)
        for q in range(4):
            m = V1[r * 4 + q] or seq[(j * 4 + q) % 3]
            ev('arp', t + q * dt / 4, S.nota_pluck, m, 0.5, 0.12, pan=0.35 * (1 if q % 2 else -1))
    # --- harmonia por meio compasso
    if r % 2 == 0:
        d2 = tb(k + 2) - t; vs = sorted(em(p, 57) for p in cls)
        if drop:
            for m in vs + [vs[0] + 12]: ev('gate', t, S.nota_pad, m, d2 * 0.99, 0.85, 0.01, 0.15)
            GATE_JAN.append((t, tb(k + 2)))
            if nome == 'drop2b' or (nome == 'drop2' and r >= 257):   # sem o coro de verdade: o coro "aah" sintetizado
                for i_, m in enumerate(sorted(em(p, 64) for p in cls)): ev('coro', t, S.nota_coro, m, d2 * 0.95, 0.45, pan=(i_ - 1) * 0.5)
        else:
            ev('pad', t, S.nota_pad, em(baixo, 45), d2, 0.6, 0.3, 1.2)
            for m in vs: ev('pad', t, S.nota_pad, m, d2, 0.7, 0.4 if nome.startswith('break') else 0.25, 1.3)
    # --- respiro: o coro picotado em semicolcheias (cada picote do seu lugar no c. 1–8)
    if nome == 'respiro':
        for q in range(4):
            if (j * 4 + q) % 16 in (3, 11) and i < 16: continue
            ev('chop', t + q * dt / 4 - 0.01, corte, r + q / 4, r + q / 4 + 0.19, 0.8 + 0.2 * (q == 0), 0.01, 0.02)

# --- o coro de longe na intro, os golpes no groove e nos drops
ev('longe', tb(16) - 0.05, corte, 0, 6.6, 1.0, 0.05, 0.3); ev('longe', tb(48) - 0.05, corte, 0, 6.6, 1.0, 0.05, 0.3)
for k0 in (K('groove') + 16, K('groove') + 48): golpes(k0, 0.9)
for k0 in (K('drop1'), K('drop1') + 32): golpes(k0, 1.0)
for k0 in (K('drop2b'), K('drop2b') + 16, K('drop2b') + 32, K('drop2b') + 48): golpes(k0, 1.0)
for i in range(8):                                                   # drop 2b, último compasso: "Di" em metralhadora
    for q in range(2 if i < 4 else 4):
        ev('golpe', tb(K('drop2b') + 56 + i + q / (2 if i < 4 else 4)) - 0.01, corte, 0, 0.3 if i < 4 else 0.18, 0.7 + 0.04 * i, 0.01, 0.02)
# --- o tema ("Dies irae… cum Sibylla", soprano c. 1–8) no lead
for o, v in ((0, 1.0), (-12, 0.5)): tema('lead', K('drop1'), o, v)
for o, v in ((0, 1.0), (-12, 0.5), (12, 0.45)): tema('lead', K('drop1') + 32, o, v)
for k0 in (K('drop2b'), K('drop2b') + 32):
    for o, v in ((0, 1.0), (-12, 0.5), (12, 0.45)): tema('lead', k0, o, v)
tema('lead', kr(208), 12, 0.55, [n for n in SOP if n[0] >= 207], 208)          # drop 2: o lead dobra o soprano 8ª acima, baixinho
tema('leadf', K('outro'), -12, 0.8)
# --- efeitos e automação (filtros em Hz)
C_ARP = [(0, 250)]; C_LF = [(0, 3000)]
for nome, f0, f1 in (('intro', 250, 1300), ('groove', 1300, 3500), ('break1', 500, 700), ('build1', 800, 9000),
                     ('drop1', 6000, 7000), ('respiro', 500, 1500), ('break2', 500, 1400), ('build2', 1400, 9000),
                     ('drop2', 6000, 7500), ('drop2b', 7500, 8000), ('outro', 5000, 300)):
    C_ARP += [(tb(K(nome)) + 0.01, f0), (tb(K(nome, 1)) - 0.01, f1)]
C_CHOP = [(0, 600), (tb(K('respiro')), 600), (tb(K('respiro', 1)), 7000), (DUR, 7000)]
C_LF += [(tb(K('outro')), 3000), (tb(K('outro') + 32), 500)]
ev('fx', tb(0), S.subida, tb(64) - tb(0), 0.3)
rufo(K('build1', 1) - 17, K('drop1') - 1, 1.0); ev('fx', tb(K('build1')), S.subida, tb(K('drop1') - 1) - tb(K('build1')), 0.7)
rufo(kr(190), kr(206), 1.0, 64); ev('fx', tb(kr(156)), S.subida, tb(kr(206)) - tb(kr(156)), 0.9)
rufo(K('respiro') + 24, K('respiro', 1), 0.6, 24)
for nome, v in (('groove', 0.6), ('break1', 0.6), ('drop1', 1.0), ('break2', 0.6), ('drop2', 1.0), ('drop2b', 1.0), ('outro', 0.7)):
    ev('fx', tb(K(nome)), S.impacto, v); ev('pratos', tb(K(nome)), S.prato, v)
# --- o fim: o coro sozinho ("Dies irae, dies illa", c. 1–2 e 3–4 da gravação) e um Ré menor
ev('final', T_FIM - 0.08, corte, 0, 6.6, 1.0, 0.08, 0.5)
T_ACO = T_FIM + tr(6.6) - tr(0) + 0.3
for m in (38, 50, 57, 62, 65, 69, 74): ev('fim', T_ACO, S.nota_pad, m, 4.5, 0.65, 0.05, 4.0)
ev('fim', T_ACO, S.gran_cassa, 0.9); ev('fim', T_ACO, S.timpano, 38, 0.9)
C_ARP.append((DUR, 300)); C_LF.append((DUR, 500)); KICKS.sort()
def mmss(t): return f'{int(t // 60)}:{t % 60:04.1f}'
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for n, a, b in SECOES: print(f'  {mmss(tb(a))}  {n:8s} batidas {a}–{b}' + (f'  (R {RS[a]}–{RS[b - 1] + 1})' if GRAV[a] else ''))
print(f'  {mmss(T_FIM)}  o coro sozinho; {mmss(T_ACO)} Ré menor')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- render
NA = int(DUR * SR) + SR; TT = np.arange(NA) / SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(F32)
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=F32)
GATE = np.ones(NA, dtype=F32)
for k, (a, b) in enumerate(GATE_JAN):
    i0, i1 = int(a * SR), int(b * SR); x = (TT[i0:i1] - a) / (b - a) * 8
    GATE[i0:i1] = PADRAO[(x.astype(int) + 8 * (k % 2)) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(F32)
CALA = np.ones(NA, dtype=F32)
for a, b in SILS:
    i0, i1 = int(a * SR), int(b * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
def rampa(niveis):
    p = [(0, niveis[SECOES[0][0]][0])]
    for n, a, b in SECOES: p += [(tb(a) + 0.01, niveis[n][0]), (tb(b) - 0.01, niveis[n][1])]
    p.append((DUR, p[-1][1])); return np.interp(TT, *zip(*p)).astype(F32)
MUDO = CALA * rampa({'intro': (0.45, 0.6), 'groove': (0.75, 0.82), 'break1': (0.5, 0.55), 'build1': (0.6, 0.9),
                     'drop1': (1, 1), 'respiro': (0.6, 0.78), 'break2': (0.5, 0.72), 'build2': (0.72, 0.92),
                     'drop2': (1, 1), 'drop2b': (1, 1), 'outro': (0.9, 0.4)})
V_ORQ = CALA * rampa({'intro': (0, 0), 'groove': (0, 0), 'break1': (1, 1), 'build1': (0.75, 0.5), 'drop1': (0, 0),
                      'respiro': (0, 0), 'break2': (1, 0.7), 'build2': (0.6, 0.5), 'drop2': (0.4, 0.4),
                      'drop2b': (0.3, 0), 'outro': (0, 0)})
def render(nome):
    x = np.zeros((NA, 2), dtype=F32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        y = np.asarray(fn(*args), dtype=F32)
        if y.ndim == 2: i = int(t0 * SR); k = min(len(y), NA - i); x[i:i + k] += y[:k] * g
        else: S.somar(x, y, t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def le_grav(x):
    """cola os dois trechos da gravação na faixa: R 0–75 (breakdown 1 + build 1) e R 84–fim (breakdown 2 → drop 2)"""
    y = np.zeros((NA, 2), dtype=F32)
    for r0, r1, pre, sai in ((0, 75, 0.25, 0.03), (84, None, 0.12, 0.5)):
        i0 = int((tr(r0) - pre) * SR); i1 = int(tr(r1) * SR) if r1 else len(x); s = x[i0:i1].copy()
        a = int(pre * SR * 0.6); z = int(sai * SR)
        s[:a] *= np.linspace(0, 1, a, dtype=F32)[:, None]; s[-z:] *= np.linspace(1, 0, z, dtype=F32)[:, None]
        j = int((tb(kr(r0)) - pre) * SR); y[j:j + len(s)] += s
    return y

# --- o coro, 1:1 no tempo da gravação
print('coro…', flush=True)
voz = le_grav(CORO)
voz = S.pico(S.hp(voz, 110), 3000, 2.5, 0.8).astype(F32)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1).astype(np.float64), 6).clip(1e-10))
ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz = (voz * np.minimum(2.0, (nv / ref) ** -0.35)[:, None]).astype(F32)
cont = np.clip(np.log10(nv[::441] / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(F32); del nv
def duck(x, prof): return x * (1 - prof * DUCK_C)[:, None]
def sc(x, prof, solta=0.12): return S.sidechain(x, KICKS, prof, solta).astype(F32)
orq, _ = sf.read(str(DADOS / 'orquestra.wav'), dtype='float32')
orq = S.hp(le_grav(orq), 140).astype(F32) * V_ORQ[:, None]

mix = np.zeros((NA, 2), dtype=F32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, pista=True):
    global mix, envio
    x = np.asarray(x, dtype=F32); x = x * F32(ganho_ref(x, ref_db))
    if pista: x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
voz = voz * F32(ganho_ref(voz, -12.0)); mix += voz
sala_voz = (S.reverb(voz, seg=4.0, escuro=6500, pre=0.04) * 0.3).astype(F32); del voz
entra(orq, -19, 0.15, pista=False); del orq
x = S.pico(S.hp(render('golpe'), 150), 3000, 3.0, 0.8); entra(x, -13.5, 0.45); del x
x = S.lp_var(S.hp(render('chop'), 200), curva(C_CHOP), q=1.2); entra(sc(x, 0.3), -15, 0.5); del x
x = S.lp(S.hp(render('longe'), 300), 1800); entra(x, -24, 2.5); del x
x = render('final'); x = x * F32(ganho_ref(x, -12.0)); mix += x
sala_voz += (S.reverb(x, seg=6.0, escuro=6000, pre=0.05) * 0.6).astype(F32); del x
entra(duck(sc(S.lp_var(S.hp(render('arp'), 200), curva(C_ARP), q=1.5), 0.45), 0.4), -21, 0.3)
entra(duck(sc(render('pad'), 0.55), 0.45), -21, 0.5)
entra(duck(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], 0.4), -20, 0.35)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.4), -23, 0.7)
entra(duck(sc(S.lp_var(S.hp(render('leadf'), 200), curva(C_LF), q=1.3), 0.3), 0.4), -19, 0.4)
entra(duck(sc(S.delay_pingpong(S.hp(render('lead'), 250), 3 * PER / 4, 0.28, corte=5000), 0.4), 0.35), -16.5, 0.35)
entra(duck(sc(S.hp(render('acid'), 120), 0.6, 0.08), 0.3), -22, 0.1)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.08), -17.5)
entra(sc(S.lp(render('sub'), 300), 0.4), -21)
entra(render('bumbod'), -14)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 300), -18)
entra(render('grancassa'), -17, 0.3)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(render('ride'), -28, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -24, 0.2)
entra(S.lp(render('fx'), 9000), -23, 0.2)
x = render('fim'); entra(x, -19, 0.6, pista=False); del x
print('sala…', flush=True)
entra(S.reverb(envio, seg=4.0, escuro=7000, pre=0.03) * CALA[:, None], -19, pista=False); del envio
mix += sala_voz; del sala_voz
# o volume geral conta a história: breakdowns e builds mais baixos (o coro + orquestra da gravação são altos), drops no talo
mix *= rampa({'intro': (1, 1), 'groove': (1, 1), 'break1': (0.6, 0.62), 'build1': (0.62, 0.8), 'drop1': (1, 1),
              'respiro': (0.9, 0.9), 'break2': (0.6, 0.68), 'build2': (0.68, 0.85), 'drop2': (1, 1), 'drop2b': (1, 1),
              'outro': (1, 1)})[:, None]
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s; pico {np.abs(mix).max():.2f}')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:8s} {db(tb(a) + 0.02, tb(b) - 0.02):6.1f} dB')
for a, b in SILS: print(f'  silêncio {mmss(a)} {db(a + 0.03, b - 0.02):6.1f} dB')
print(f'  final    {db(T_FIM, T_ACO):6.1f} dB')
