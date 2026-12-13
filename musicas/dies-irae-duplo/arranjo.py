"""OS DOIS DIES IRAE: Mozart (Requiem K. 626) × Verdi (Messa da Requiem) num trance escuro e pesado, com os DOIS coros
de verdade — Mozart: Abbado, Berliner Philharmoniker, Coro da Rádio Sueca (Salzburgo, 1999); Verdi: Nézet-Séguin, Met
Orchestra and Chorus (2021). Cresce em cima da Dies Irae – Cyber Sacred Rage (../dies-irae-mozart, aprovada).
Nenhum coro é esticado: cada bloco cantado anda na grade da própria gravação (Mozart ~144 bpm, Verdi ~160 → ~152) e a
pista faz a ponte — acelera nas viradas, num Ré maior (a dominante), pra cair no Sol menor do Verdi; o Sol menor volta
pro Ré menor do Mozart como subdominante. No drop final os dois temas se revezam de 4 em 4 compassos (Sol menor do
Verdi / Ré menor do Mozart), cada um com os golpes do seu coro.
Linha do tempo (R = batida da gravação; no Mozart c. n = R 4(n−1), no Verdi também):
  ABERTURA: os 4 martelos do Verdi (R 0–8), sozinhos → intro (32 bat., 144, o riff do Mozart) → groove (32)
  → BREAKDOWN 1 = Mozart R 0–32 → BUILD 1 = Mozart R 32–76 → silêncio → DROP 1 (64, 146, o tema do Mozart)
  → VIRADA 1 (16 bat., 146 → 160, Ré maior) → silêncio → VERDI 1 = Verdi R 0–80 (c. 1–20: martelos, escalas e o
  "Dies irae" do coro, tudo por cima do drop) → respiro (32, 146: o coro do Mozart picotado)
  → BREAKDOWN 2 = Mozart R 84–156 → BUILD 2 = Mozart R 156–208 → silêncio com o "cunc-" → DROP 3 = Mozart R 208–272
  → VIRADA 2 (8 bat.) → silêncio → BUILD do Verdi = R 112–144 (c. 29–36) → SUSPENSO = R 144–180 (c. 37–45, o
  rallentando; sem bateria) → DROP 4 = Verdi R 180–212 (c. 46–53, o "Dies irae" ff)
  → DROP FINAL (64 bat., 156: os dois temas se revezando) → outro (32) → um martelo do Verdi, o "Dies irae, dies illa"
  do Mozart sozinho, e um Ré menor.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'; MOZ = AQUI.parent / 'dies-irae-mozart/dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor')); sys.path.insert(0, str(AQUI.parent / 'dies-irae'))
import sinte as S
import partitura as PT                                               # o Verdi (a leitura da Year 3022)
SR = S.SR; RNG = np.random.default_rng(1874); F32 = np.float32
AFIN = 0.04                                                          # Abbado +6 cents, Met +2: fica no meio
_mtof = S.mtof
S.mtof = lambda m: _mtof(np.asarray(m, dtype=float) + AFIN)
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- a partitura do Mozart (por batida R)
P = {p['nome']: p['notas'] for p in json.load(open(MOZ / 'notas.json'))['pautas']}
def soando(nome, r):
    return [m for c, pos, d, ms, *_ in P[nome] for m in ms if (c - 1) * 4 + pos <= r + 1e-6 < (c - 1) * 4 + pos + d - 1e-6]
BASS = []; CLS = []; V1 = []
for r in range(272):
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
TEMA_M = [n for n in SOP if n[0] < 32]
TEMA_V = [((c - 1) * 4 + t, d, m) for c, t, d, m in PT.TEMA]         # o soprano do Verdi (o "Dies irae" descendo)
def riff_v(r):
    """as escalas das cordas do Verdi nas 4 semicolcheias da batida R (None onde não corre nada)"""
    n = r // 4 + 1; rs = PT.rapidas(n); out = []
    for q in range(4):
        x = r % 4 + q / 4; m = [mm for t, d, mm in rs if t - 1e-6 <= x < t + d - 1e-6]; out.append(max(m) if m else None)
    return out
def harm(modo, r):
    """(baixo, classes, riff das 4 semicolcheias) na batida R do Mozart ('M'), do Verdi ('V') ou no Ré maior da virada"""
    if modo == 'M': return BASS[r], CLS[r], V1[r * 4:r * 4 + 4]
    if modo == 'V':
        pcs, bx = PT.HARM[(r // 4 + 1, (r % 4) // 2)]
        if len(pcs) < 3: pcs = list(dict.fromkeys(list(pcs) + [bx, (bx + 3) % 12, (bx + 7) % 12]))[:3]
        return bx, list(pcs[:3]), riff_v(r)
    return 2, [2, 6, 9], [None] * 4

# ---------------------------------------------------------------- as gravações e a linha do tempo
BAT = {'M': np.array(json.load(open(MOZ / 'batidas.json'))['lisa']), 'V': np.array(json.load(open(DADOS / 'batidas-verdi.json'))['lisa'])}
def tr(f, r): return float(np.interp(r, np.arange(len(BAT[f])), BAT[f]))   # batida da gravação → segundos nela
FORMA = [('abertura', 'V', 0, 8), ('intro', 'E', 32, 144, 144, 'M'), ('groove', 'E', 32, 144, 144, 'M'),
         ('break1', 'M', 0, 32), ('build1', 'M', 32, 76), ('drop1', 'E', 64, 146, 146, 'M'),
         ('virada1', 'E', 16, 146, 160, 'D'), ('verdi1', 'V', 0, 80), ('respiro', 'E', 32, 146, 146, 'M'),
         ('break2', 'M', 84, 156), ('build2', 'M', 156, 208), ('drop3', 'M', 208, 272),
         ('virada2', 'E', 8, 148, 154, 'D'), ('vbuild', 'V', 112, 144), ('vsusp', 'V', 144, 180), ('vdrop', 'V', 180, 212),
         ('final', 'E', 64, 156, 156, 'F'), ('outro', 'E', 32, 156, 156, 'M')]
TB = [0.35]; SEC = []; RS = []; MODO = []; GRAV = []; SECOES = []    # por batida da faixa
for nome, tipo, *a in FORMA:
    k0 = len(SEC)
    if tipo == 'E':
        n, b0, b1, modo = a
        for i in range(n):
            SEC.append(nome); GRAV.append(None); TB.append(TB[-1] + 60 / (b0 + (b1 - b0) * i / max(1, n - 1)))
            if modo == 'F':                                          # o drop final: Verdi c. 5–8 / Mozart c. 1–4 / Verdi / Mozart c. 5–8
                fr = i // 16; MODO.append('V' if fr % 2 == 0 else 'M'); RS.append(16 + i % 16 if fr != 1 else i % 16)
            else: MODO.append(modo); RS.append(i % 32)
    else:
        for r in range(*a): SEC.append(nome); GRAV.append(tipo); MODO.append(tipo); RS.append(r); TB.append(TB[-1] + BAT[tipo][r + 1] - BAT[tipo][r])
    SECOES.append((nome, k0, len(SEC)))
TB = np.array(TB); K_FIM = len(SEC)
def tb(k): return float(np.interp(k, np.arange(len(TB)), TB))
def K(nome, ponta=0): return next(a if ponta == 0 else b for n, a, b in SECOES if n == nome)
def kb(nome, r): return K(nome) + r - RS[K(nome)]                    # batida R da gravação, dentro da seção → batida da faixa
PER = 60 / 150
T_FIM = tb(K_FIM); DUR = T_FIM + 15.0
SILS = [(tb(K('drop1') - 1), tb(K('drop1'))), (tb(K('verdi1') - 1), tb(K('verdi1'))), (tb(kb('build2', 206)), tb(K('drop3'))),
        (tb(K('vbuild') - 1), tb(K('vbuild'))), (tb(kb('vsusp', 176)), tb(K('vdrop')))]
DROPS = ('drop1', 'verdi1', 'drop3', 'vdrop', 'final')

# ---------------------------------------------------------------- os coros das gravações (picotes colados inteiros)
CORO = {'M': sf.read(str(MOZ / 'vocals.wav'), dtype='float32')[0], 'V': sf.read(str(DADOS / 'verdi-coro.wav'), dtype='float32')[0]}
def corte(f, r0, r1, vel=1.0, pre=0.03, solta=0.04, fonte=None):
    """um pedaço do coro f ('M' ou 'V') entre as batidas r0 e r1 da gravação, sem mexer no tempo nem na altura"""
    x = CORO[f] if fonte is None else fonte
    i0 = int((tr(f, r0) - pre) * SR); i1 = int(tr(f, r1) * SR); y = x[i0:i1].copy()
    a = int(pre * SR * 0.6); s = int(solta * SR)
    y[:a] *= np.linspace(0, 1, a, dtype=F32)[:, None]; y[-s:] *= np.linspace(1, 0, s, dtype=F32)[:, None]
    return y * F32(vel)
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
GOLPES = {'M': ((0, 0, 1), (2, 2, 3), (4, 4, 5), (5, 5, 6.4)),       # Mozart c. 1–2: "Di! es! i-rae!"
          'V': ((0, 16, 17.2), (2, 18, 18.9), (3, 19, 19.9), (4, 20, 21.3))}   # Verdi c. 5–6: "Di-es i-rae" descendo
def golpes(f, k0, v=1.0):
    for dk, r0, r1 in GOLPES[f]: ev('golpe' + f, tb(k0 + dk) - 0.03, corte, f, r0, r1, v)
def tema(faixa, k0, notas, r0, transp=0, vel=1.0):
    for t, d, m in notas:
        ta = tb(k0 + t - r0); ev(faixa, ta, S.nota_lead, m + transp, (tb(k0 + t - r0 + d) - ta) * 0.92, vel)
ACID = [0, 0, 12, 0, 0, 12, 0, 7, 0, 0, 12, 0, 12, 0, 7, 12]
for k in range(K_FIM):
    nome = SEC[k]; a, z = K(nome), K(nome, 1); fr = (k - a) / max(1, z - a - 1); i = k - a
    t = tb(k); dt = tb(k + 1) - t; r = RS[k]; baixo, cls, riff = harm(MODO[k], r); drop = nome in DROPS
    if nome == 'abertura' or any(s0 - 1e-6 <= t < s1 - 1e-6 for s0, s1 in SILS): continue
    j = (r if GRAV[k] else i) % 4
    so_baixos = nome == 'build2' and any(a0 <= r < a0 + 8 for a0 in (158, 174, 190))    # os baixos do Mozart perguntam
    martelo = nome == 'verdi1' and (r < 8 or 40 <= r < 48)            # os compassos de martelo do Verdi
    # --- bateria
    if nome == 'intro':
        if i >= 8: kick(t, 0.35 + 0.4 * fr, 'bumbof')
        if i >= 16: ev('chimbal', t + dt / 2, S.chimbal, False, 0.2 + 0.2 * fr, pan=0.3)
    elif nome in ('break1', 'vsusp'): pass
    elif nome == 'break2':
        if r >= 120: kick(t, 0.3 + 0.5 * (r - 120) / 36, 'bumbof'); ev('chimbal', t + dt / 2, S.chimbal, False, 0.3, pan=0.3)
    elif nome == 'respiro':
        if i >= 16: kick(t, 0.4 + 0.5 * (i - 16) / 16, 'bumbof')
    elif nome in ('build1', 'virada1', 'virada2', 'vbuild'):
        kick(t, 0.6 + 0.4 * fr, 'bumbof' if (nome == 'build1' and fr < 0.3) else 'bumbo')
        ev('aberto', t + dt / 2, S.chimbal, True, 0.3 + 0.3 * fr, pan=-0.15)
        if nome == 'vbuild' and j % 2: ev('palma', t, S.palma, 0.85)
        if fr > 0.8 and nome != 'vbuild': kick(t + dt / 2, 0.6 + 0.3 * fr)
        if nome == 'vbuild' and i >= 16:
            for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
    elif nome == 'build2':
        if so_baixos: kick(t, 0.6, 'bumbof')
        else:
            kick(t, 0.85 + 0.15 * fr); ev('aberto', t + dt / 2, S.chimbal, True, 0.45, pan=-0.15)
            if j % 2: ev('palma', t, S.palma, 0.8)
            if r >= 202: kick(t + dt / 2, 0.9)
    elif nome == 'outro':
        if i < 16:
            kick(t, 0.95 - 0.3 * i / 16); ev('aberto', t + dt / 2, S.chimbal, True, 0.4, pan=-0.15)
        elif i < 24: kick(t, 0.7 - 0.4 * (i - 16) / 8, 'bumbof')
    elif martelo:                                                    # o bumbo e a gran cassa batem junto com os martelos
        if r % 2 == 0: kick(t, 1.0, 'bumbod'); ev('grancassa', t, S.gran_cassa, 1.0); ev('pratos', t, S.prato, 0.5)
    else:                                                            # groove e drops
        kick(t, 1.0 if drop else 0.85, 'bumbod' if drop else 'bumbo')
        ev('aberto', t + dt / 2, S.chimbal, True, 0.6 if drop else 0.42, pan=-0.15)
        if j % 2: ev('palma', t, S.palma, 1.0 if drop else 0.75)
        for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
        if nome in ('drop3', 'vdrop', 'final') or (nome == 'verdi1' and r >= 48): ev('ride', t, ride, 0.5 + (0.2 if j == 0 else 0), pan=0.35)
        if drop and i % 16 == 0: ev('pratos', t, S.prato, 0.8)
        if drop and i % 32 == 0: ev('grancassa', t, S.gran_cassa, 1.0)
    # --- baixo rolante (3 semicolcheias entre os bumbos) e sub
    rola = (drop and not martelo) or nome in ('groove', 'virada1', 'virada2', 'vbuild') or (nome == 'build1' and fr >= 0.3) \
        or (nome == 'build2' and not so_baixos) or (nome == 'outro' and i < 16) or (nome == 'intro' and i >= 24)
    if rola:
        for q in (1, 2, 3): ev('baixo', t + q * dt / 4, S.nota_baixo, em(baixo, 33), dt / 4 * 0.8, 0.9)
    elif not martelo and (j == 0 or i == 0 or baixo != harm(MODO[k - 1], RS[k - 1])[0]):
        ev('sub', t, S.nota_baixo, em(baixo, 26), dt * (4 - j) * 0.98, 0.7)
    # --- acid (só nos drops): semicolcheias no baixo da harmonia
    if drop and not martelo:
        for q in range(4):
            n = ACID[(j * 4 + q) % 16]
            ev('acid', t + q * dt / 4, S.nota_acid, em(baixo, 38) + n, dt / 4 * 0.85, 0.8, n == 12 or q == 0, 700 + 1500 * fr)
    # --- o riff: o tremolo dos violinos do Mozart / as escalas das cordas do Verdi (senão, o acorde em arpejo)
    if not martelo and (nome != 'break1' or i >= 16):
        seq = sorted(em(p, 62) for p in cls)
        for q in range(4):
            m = riff[q] or seq[(j * 4 + q) % len(seq)]
            ev('arp', t + q * dt / 4, S.nota_pluck, m, 0.5, 0.12, pan=0.35 * (1 if q % 2 else -1))
    # --- harmonia por meio compasso
    if j % 2 == 0 and not martelo:
        d2 = tb(k + 2) - t; vs = sorted(em(p, 57) for p in cls)
        if drop:
            for m in vs + [vs[0] + 12]: ev('gate', t, S.nota_pad, m, d2 * 0.99, 0.85, 0.01, 0.15)
            GATE_JAN.append((t, tb(k + 2)))
            if nome == 'final' or (nome == 'drop3' and r >= 257):    # sem coro de verdade: o coro "aah" sintetizado
                for i_, m in enumerate(sorted(em(p, 64) for p in cls)): ev('coro', t, S.nota_coro, m, d2 * 0.95, 0.45, pan=(i_ - 1) * 0.5)
        else:
            ev('pad', t, S.nota_pad, em(baixo, 45), d2, 0.6, 0.3, 1.2)
            for m in vs: ev('pad', t, S.nota_pad, m, d2, 0.7, 0.4 if nome in ('break1', 'break2', 'vsusp') else 0.25, 1.3)
    # --- respiro: o coro do Mozart picotado em semicolcheias (cada picote do seu lugar no c. 1–8)
    if nome == 'respiro':
        for q in range(4):
            if (j * 4 + q) % 16 in (3, 11) and i < 16: continue
            ev('chop', t + q * dt / 4 - 0.01, corte, 'M', r + q / 4, r + q / 4 + 0.19, 0.8 + 0.2 * (q == 0), 0.01, 0.02)

# --- os coros como instrumento: de longe na intro, golpes no groove e nos drops
ev('longe', tb(K('intro') + 8) - 0.05, corte, 'M', 0, 6.6, 1.0, 0.05, 0.3)
golpes('M', K('groove') + 16, 0.9)
for k0 in (K('drop1'), K('drop1') + 32): golpes('M', k0, 1.0)
for fr_, f in enumerate('VMVM'):                                     # o drop final: cada tema com os golpes do seu coro
    golpes(f, K('final') + 16 * fr_, 1.0)
    if fr_ < 3: golpes(f, K('final') + 16 * fr_ + 8, 0.85)
for i in range(8):                                                   # último compasso do drop final: "Di" em metralhadora, um coro de cada lado
    n = 2 if i < 4 else 4
    for q in range(n):
        f = 'VM'[(i * n + q) % 2]; r0 = GOLPES[f][0][1]
        ev('golpe' + f, tb(K('final') + 56 + i + q / n) - 0.01, corte, f, r0, r0 + (0.3 if i < 4 else 0.18), 0.7 + 0.04 * i, 0.01, 0.02)
# --- os temas no lead
for o, v in ((0, 1.0), (-12, 0.5)): tema('lead', K('drop1'), TEMA_M, 0, o, v)
for o, v in ((0, 1.0), (-12, 0.5), (12, 0.45)): tema('lead', K('drop1') + 32, TEMA_M, 0, o, v)
tema('lead', K('drop3'), [n for n in SOP if n[0] >= 207], 208, 12, 0.55)             # dobra o soprano do Mozart 8ª acima, baixinho
tema('lead', K('vdrop'), [n for n in TEMA_V if 180 <= n[0] < 212], 180, 0, 0.6)       # dobra o soprano do Verdi
for fr_ in range(4):
    k0 = K('final') + 16 * fr_
    notas, r0 = ([n for n in TEMA_V if 16 <= n[0] < 32], 16) if fr_ % 2 == 0 else ([n for n in TEMA_M if 16 * (fr_ // 2) <= n[0] < 16 * (fr_ // 2) + 16], 16 * (fr_ // 2))
    for o, v in ((0, 1.0), (-12, 0.5)) + (((12, 0.45),) if fr_ >= 2 else ()): tema('lead', k0, notas, r0, o, v)
tema('leadf', K('outro'), TEMA_M, 0, -12, 0.8)
# --- efeitos e automação (filtros em Hz)
C_ARP = [(0, 250)]
for nome, f0, f1 in (('intro', 250, 1300), ('groove', 1300, 3500), ('break1', 500, 700), ('build1', 800, 9000),
                     ('drop1', 6000, 7000), ('virada1', 3000, 9000), ('verdi1', 6000, 7500), ('respiro', 500, 1500),
                     ('break2', 500, 1400), ('build2', 1400, 9000), ('drop3', 6000, 7500), ('virada2', 4000, 9000),
                     ('vbuild', 2500, 6000), ('vsusp', 1200, 5000), ('vdrop', 6500, 7500), ('final', 7500, 8000), ('outro', 5000, 300)):
    C_ARP += [(tb(K(nome)) + 0.01, f0), (tb(K(nome, 1)) - 0.01, f1)]
C_CHOP = [(0, 600), (tb(K('respiro')), 600), (tb(K('respiro', 1)), 7000), (DUR, 7000)]
C_LF = [(0, 3000), (tb(K('outro')), 3000), (tb(K('outro') + 24), 500), (DUR, 500)]
rufo(K('build1', 1) - 17, K('drop1') - 1, 1.0); ev('fx', tb(K('build1')), S.subida, tb(K('drop1') - 1) - tb(K('build1')), 0.7)
rufo(K('virada1') + 4, K('verdi1') - 1, 1.0, 40); ev('fx', tb(K('virada1')), S.subida, tb(K('verdi1') - 1) - tb(K('virada1')), 0.9)
rufo(kb('build2', 190), kb('build2', 206), 1.0, 64); ev('fx', tb(K('build2')), S.subida, tb(kb('build2', 206)) - tb(K('build2')), 0.9)
rufo(K('virada2'), K('vbuild') - 1, 1.0, 24); ev('fx', tb(K('virada2')), S.subida, tb(K('vbuild') - 1) - tb(K('virada2')), 0.8)
rufo(kb('vsusp', 160), kb('vsusp', 176), 0.9, 56); ev('fx', tb(K('vsusp')), S.subida, tb(kb('vsusp', 176)) - tb(K('vsusp')), 1.0)
rufo(K('respiro') + 24, K('respiro', 1), 0.6, 24)
for nome, v in (('groove', 0.6), ('break1', 0.6), ('drop1', 1.0), ('verdi1', 1.0), ('respiro', 0.6), ('break2', 0.6), ('drop3', 1.0),
                ('vbuild', 0.7), ('vdrop', 1.0), ('final', 1.0), ('outro', 0.7)):
    ev('fx', tb(K(nome)), S.impacto, v); ev('pratos', tb(K(nome)), S.prato, v)
# --- o fim: um martelo do Verdi (a gravação inteira), o "Dies irae, dies illa" do Mozart sozinho e um Ré menor
T_MOZ = T_FIM + 1.6; T_ACO = T_MOZ + tr('M', 6.6) - tr('M', 0) + 0.3
for m in (38, 50, 57, 62, 65, 69, 74): ev('fim', T_ACO, S.nota_pad, m, 4.5, 0.65, 0.05, 4.0)
ev('fim', T_ACO, S.gran_cassa, 0.9); ev('fim', T_ACO, S.timpano, 38, 0.9)
C_ARP.append((DUR, 300)); KICKS.sort()
def mmss(t): return f'{int(t // 60)}:{t % 60:04.1f}'
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for n, a, b in SECOES: print(f'  {mmss(tb(a))}  {n:8s} batidas {a}–{b}' + (f'  ({GRAV[a]} R {RS[a]}–{RS[b - 1] + 1})' if GRAV[a] else ''))
print(f'  {mmss(T_FIM)}  martelo; {mmss(T_MOZ)} o coro do Mozart sozinho; {mmss(T_ACO)} Ré menor')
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
def rampa(niveis, padrao=(1, 1)):
    p = [(0, niveis.get(SECOES[0][0], padrao)[0])]
    for n, a, b in SECOES: p += [(tb(a) + 0.01, niveis.get(n, padrao)[0]), (tb(b) - 0.01, niveis.get(n, padrao)[1])]
    p.append((DUR, p[-1][1])); return np.interp(TT, *zip(*p)).astype(F32)
MUDO = CALA * rampa({'intro': (0.45, 0.6), 'groove': (0.75, 0.82), 'break1': (0.5, 0.55), 'build1': (0.6, 0.9),
                     'virada1': (0.85, 1), 'respiro': (0.6, 0.78), 'break2': (0.5, 0.72), 'build2': (0.72, 0.92),
                     'virada2': (0.9, 1), 'vbuild': (0.8, 0.92), 'vsusp': (0.55, 0.8), 'outro': (0.9, 0.4)})
CALA_M = CALA.copy(); i0, i1 = int(SILS[2][0] * SR), int(SILS[2][1] * SR); CALA_M[i0:i1] = 1    # o "cunc-" fica
CALA_V = CALA.copy(); i0, i1 = int(SILS[4][0] * SR), int(SILS[4][1] * SR); CALA_V[i0:i1] = 1    # a escala do c. 45 do Verdi fica
V_ORQ = {'M': CALA * rampa({'break1': (1, 1), 'build1': (0.75, 0.5), 'break2': (1, 0.7), 'build2': (0.6, 0.5), 'drop3': (0.4, 0.4)}, (0, 0)),
         'V': CALA_V * rampa({'abertura': (1, 1), 'verdi1': (0.8, 0.8), 'vbuild': (0.75, 0.75), 'vsusp': (1, 1), 'vdrop': (0.8, 0.8)}, (0, 0))}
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
# os trechos das gravações na faixa: (seção onde começa, R inicial, R final ou None = até o fim, pré-rolo, saída)
TRECHOS = {'M': (('break1', 0, 75, 0.25, 0.03), ('break2', 84, None, 0.12, 0.5)),
           'V': (('abertura', 0, 7.9, 0.3, 0.25), ('verdi1', 0, 80, 0.02, 0.12), ('vbuild', 112, 212, 0.05, 0.1))}
def cola(f, x, extra=()):
    y = np.zeros((NA, 2), dtype=F32)
    for nome, r0, r1, pre, sai in TRECHOS[f] + tuple(extra):
        i0 = int((tr(f, r0) - pre) * SR); i1 = int(tr(f, r1) * SR) if r1 else len(x); s = x[i0:i1].copy()
        a = max(1, int(pre * SR * 0.6)); z = int(sai * SR)
        s[:a] *= np.linspace(0, 1, a, dtype=F32)[:, None]; s[-z:] *= np.linspace(1, 0, z, dtype=F32)[:, None]
        j = int(((nome if isinstance(nome, float) else tb(K(nome))) - pre) * SR); y[j:j + len(s)] += s
    return y
FIM_V = ((T_FIM, 0, 3.6, 0.05, 0.6),)                                # o martelo final (até quase o terceiro)
def sc(x, prof, solta=0.12): return S.sidechain(x, KICKS, prof, solta).astype(F32)

print('coros…', flush=True)
voz = np.zeros((NA, 2), dtype=F32)
for f, cala in (('M', CALA_M), ('V', CALA_V)):
    v = cola(f, CORO[f], FIM_V if f == 'V' else ((T_MOZ, 0, 6.6, 0.08, 0.5),))
    v = S.pico(S.hp(v, 110), 3000, 2.5, 0.8).astype(F32) * cala[:, None]
    nv = np.sqrt(S.lp(np.mean(v ** 2, 1).astype(np.float64), 6).clip(1e-10))
    ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
    v = (v * np.minimum(2.0, (nv / ref) ** -0.35)[:, None]).astype(F32); del nv
    voz += v * F32(ganho_ref(v, -12.0)); del v
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1).astype(np.float64), 6).clip(1e-10))[::441]
cont = np.clip(np.log10(nv / np.percentile(nv[nv > 0.05 * nv.max()], 70) + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(F32); del nv
def duck(x, prof): return x * (1 - prof * DUCK_C)[:, None]

mix = np.zeros((NA, 2), dtype=F32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, pista=True):
    global mix, envio
    x = np.asarray(x, dtype=F32); x = x * F32(ganho_ref(x, ref_db))
    if pista: x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
mix += voz
sala_voz = (S.reverb(voz, seg=4.0, escuro=6500, pre=0.04) * 0.3).astype(F32); del voz
for f, ref_db in (('M', -19), ('V', -15.5)):
    orq, _ = sf.read(str((MOZ / 'orquestra.wav') if f == 'M' else (DADOS / 'verdi-orquestra.wav')), dtype='float32')
    extra = FIM_V if f == 'V' else ()
    vo = V_ORQ[f].copy()
    if f == 'V': vo[int((T_FIM - 0.1) * SR):] = 1.0
    entra(S.hp(cola(f, orq, extra), 60 if f == 'V' else 140).astype(F32) * vo[:, None], ref_db, 0.15, pista=False); del orq, vo
for f in 'MV':
    x = S.pico(S.hp(render('golpe' + f), 150), 3000, 3.0, 0.8); entra(x, -13.5, 0.45); del x
x = S.lp_var(S.hp(render('chop'), 200), curva(C_CHOP), q=1.2); entra(sc(x, 0.3), -15, 0.5); del x
x = S.lp(S.hp(render('longe'), 300), 1800); entra(x, -24, 2.5); del x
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
# o volume geral conta a história: breakdowns e builds mais baixos, drops no talo
mix *= rampa({'abertura': (0.9, 0.9), 'break1': (0.6, 0.62), 'build1': (0.62, 0.8), 'virada1': (0.85, 0.9), 'respiro': (0.9, 0.9),
              'break2': (0.6, 0.68), 'build2': (0.68, 0.85), 'virada2': (0.85, 0.9), 'vbuild': (0.8, 0.85), 'vsusp': (0.62, 0.78)})[:, None]
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s; pico {np.abs(mix).max():.2f}')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:8s} {db(tb(a) + 0.02, tb(b) - 0.02):6.1f} dB')
for a, b in SILS: print(f'  silêncio {mmss(a)} {db(a + 0.03, b - 0.02):6.1f} dB')
print(f'  final    {db(T_FIM, T_ACO):6.1f} dB')
