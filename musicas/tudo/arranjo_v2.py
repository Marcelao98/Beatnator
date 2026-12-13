"""Tudo Que Você Podia Ser (Lô Borges / Márcio Borges; Milton Nascimento, Clube da Esquina, 1972) como PROGRESSIVE /
MELODIC TRANCE, com a voz do Milton da gravação original.
Dados: dados/partitura.txt = a leitura do Retronator (lead sheet do MuseScore + o riff do solo do songbook Chediak):
Ré dórico, Dm7–Am7 / Gm7–Am7, o riff Dm7 Gm7 | Em7 Am7. dados/batidas.json = a grade da gravação (batidas.py; a banda
acelera de ~92 a ~100 bpm, e põe UM TEMPO A MAIS no interlúdio de 31–39 s: do verso 2 em diante o 1º tempo cai nas
batidas ≡ 1 mód. 4 — conferido pela melodia, pyin × partitura).
v2 (pedido dele): QUANDO O MILTON CANTA, A MÚSICA VAI NO ANDAMENTO DA GRAVAÇÃO (voz 1:1, sem esticar; a pista segue a
banda, como no Joy), e o drop cai no "Tudo que você consegue ser… ou nada". Cada estrofe fecha com o ré longo ("…ser")
e o fá–sol–lá ("sem medo" / "na estrada" / "ou nada"), e o lá cai no 1º compasso do riff: na última estrofe o "ou na-"
vem depois de 1 tempo de silêncio e o DROP entra no "da", com o riff. Logo depois o Milton canta o riff em falsete.
Forma:
  ORIGINAL (gravação intocada: o violão c. 1–4 e o verso 1, com a eletrônica entrando por baixo) → PONTE (o violão sai)
  → ACELERA 92→126 → silêncio → DROP 1 a 126 (o riff no lead, a linha "fá mi ré dó…") → tape stop →
  [no tempo da gravação] verso 2 → riff → refrão → riff → verso 3 (breakdown: piano, cordas) → riff (o bumbo volta) →
  última estrofe (build, rufo no "Tudo que você consegue ser") → silêncio → DROP 2 no "ou nada" (o riff, o Milton em
  falsete, o violão da gravação) → ACELERA 100→126 → DROP 3 (o riff em 3 oitavas) → outro → o violão da intro, sozinho.
Uso: python arranjo_v2.py <saida.wav>"""
import json, pathlib, re, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
SR = S.SR; RNG = np.random.default_rng(1972)

# ---------------------------------------------------------------- partitura
def ler_partitura():
    tre = {}; atual = None
    for linha in open(DADOS / 'partitura.txt'):
        linha = linha.split('#')[0].strip()
        if linha.startswith('trecho:'): atual = tre.setdefault(linha.split(':', 1)[1].strip(), {})
        elif atual is not None and ':' in linha:
            k, v = linha.split(':', 1); atual[k.strip()] = [c.strip() for c in v.split('|')]
    return tre
NOMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def notas(compassos):
    """'D5:2~ E5:.5 r:1' por compasso → [(tempo desde o 1º compasso, duração, midi)], ligaduras somadas"""
    out = []; t = 0.0; ligada = False
    for c in compassos:
        for tok in c.split():
            nome, d = tok.rstrip('~').split(':'); d = float(d)
            if nome != 'r':
                mm = re.match(r'([A-G])([#b]?)(-?\d)', nome)
                m = NOMES[mm[1]] + {'#': 1, 'b': -1, '': 0}[mm[2]] + 12 * (int(mm[3]) + 1)
                if ligada and out and out[-1][2] == m: out[-1] = (out[-1][0], out[-1][1] + d, m)
                else: out.append((t, d, m))
            ligada = tok.endswith('~'); t += d
    return out
P = ler_partitura()
RIFF = notas(P['solo']['outros'])                                   # 2 compassos: Dm7 Gm7 | Em7 Am7
LINHA_B = notas(P['verso-2']['voz'][4:8] + ['F5:2 G5:2', 'A5:4'])   # "fá mi ré dó ré…" ×3, o ré longo, fá sol | lá

CH = {'Dm7': [2, 5, 9, 0], 'Gm7': [7, 10, 2, 5], 'Em7': [4, 7, 11, 2], 'Am7': [9, 0, 4, 7], 'Bbmaj7': [10, 2, 5, 9]}
BAIXO = {'Bbmaj7/D': 2}
def pcs(c): return CH[c.split('/')[0]]
def raiz(c): return BAIXO.get(c, pcs(c)[0])
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(c, lo=57, n=4): return sorted(em(p, lo) for p in pcs(c)[:n])
R1, R2_ = ('Dm7', 'Gm7'), ('Em7', 'Am7'); R2 = [R1, R2_]
INTRO = [('Dm7', 'Dm7'), ('Bbmaj7/D', 'Bbmaj7/D')]
GA = ('Gm7', 'Am7'); A_ = [('Dm7', 'Dm7'), ('Am7', 'Am7')] * 2           # a parte A do verso
B_ = [GA, GA, GA, ('Em7', 'Em7'), ('Gm7', 'Gm7')]                         # a parte B: 3 linhas, "…ser", "ou na-"
VERSO1 = A_ + [GA, GA, GA, ('Dm7', 'Dm7')]

# ---------------------------------------------------------------- tempo
BAT = np.array(json.load(open(DADOS / 'batidas.json'))['lisa'])
def tb(k): return float(np.interp(k, np.arange(len(BAT)), BAT))
BPM = 126.0; Q = 60 / BPM
SECOES = []; SIL = []; cur = tb(0)
def secao(nome, n, acordes, bpms=None, grav0=None):
    """n compassos; bpms = (inicial, final) por tempo (acelerando), ou grav0 = 1ª batida da gravação (segue a banda)"""
    global cur
    base = cur - tb(grav0) if grav0 is not None else 0.0
    grade = []
    for i in range(n):
        ts = []
        for j in range(4):
            k = i * 4 + j
            if grav0 is not None: ts.append(base + tb(grav0 + k))
            else:
                b0, b1 = bpms or (BPM, BPM); bpm = b0 + (b1 - b0) * (k + 1) / (4 * n)
                ts.append(cur); cur += 60 / bpm
        if grav0 is not None: cur = base + tb(grav0 + i * 4 + 4)
        grade.append(ts + [cur])
    SECOES.append({'nome': nome, 'grade': grade, 'acordes': (acordes * n)[:n], 't0': grade[0][0], 't1': cur,
                   'grav0': grav0, 'base': base})
def silencio(q=Q):
    global cur
    SIL.append((cur, cur + q)); cur += q
secao('original', 12, INTRO * 2 + VERSO1, grav0=0)
secao('ponte', 2, INTRO, grav0=48)
secao('acelera', 8, INTRO * 2 + R2 * 2, bpms=(60 / (tb(56) - tb(55)), BPM)); silencio()
secao('drop1', 16, R2 * 4 + B_ + [R1, R2_, R1])
T_FITA = cur
# no tempo da gravação: a voz entra 1:1
secao('anacruse', 1, [('Bbmaj7/D', 'Bbmaj7/D')], grav0=57)
secao('verso2', 9, A_ + B_, grav0=61)
secao('riffA', 4, R2, grav0=97)
secao('refrao', 5, B_, grav0=113)
secao('riffB', 4, R2, grav0=133)
secao('verso3', 9, A_ + B_, grav0=149)
secao('riffC', 4, R2, grav0=185)
secao('final', 5, B_, grav0=201)
T_RESPIRA = cur - (tb(221) - tb(216.5))                            # depois do "…ser": a pista para,
SIL.append((T_RESPIRA, cur))                                       # o Milton sozinho no "ou na-", e o DROP no "da"
secao('drop2', 12, R2, grav0=221)
BASE_V = SECOES[-1]['base']                                         # gravação → faixa, do verso 2 ao drop 2
secao('acelera2', 4, R2, bpms=(60 / (tb(269) - tb(268)), BPM))
secao('drop3', 8, R2)
secao('outro', 4, R2); silencio(2 * Q)
T_FIM = cur; L_FIM = tb(16) - tb(0)
cur += L_FIM
SX = {s['nome']: s for s in SECOES}
DUR = cur + 9.0
def T(nome, bar, beat=0.0):
    g = SX[nome]['grade']; bar += int(beat // 4); beat %= 4
    if bar >= len(g): return g[-1][4] + (bar - len(g)) * 4 * Q + beat * Q
    j = int(beat); return g[bar][j] + (beat - j) * (g[bar][j + 1] - g[bar][j])

# ---------------------------------------------------------------- instrumentos de fora do motor
def piano(m, dur, vel=1.0):
    """o piano do Hope: harmônicos levemente inarmônicos, decaimento por altura, martelo e duas cordas desafinadas"""
    f = S.mtof(m); tau = float(np.clip(2.6 * (261 / f) ** 0.6, 0.35, 6)); rel = 0.18
    n = int((min(dur, tau * 2.5) + rel) * SR); tt = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 12000: break
        amp = (1 / k ** 1.1) * (0.6 + 0.4 * vel)
        s += amp * (np.sin(2 * np.pi * fk * tt) + np.sin(2 * np.pi * fk * 1.0015 * tt)) * np.exp(-tt * k ** 0.6 / tau)
    s += 0.15 * S.lp(RNG.standard_normal(n), 2500) * np.exp(-tt / 0.01)
    env = np.minimum(1, tt / 0.003) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / (rel / 3)))
    return np.tanh(0.6 * s * env) * vel
def ride(vel=1.0):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt + RNG.random() * 6) for f in (3150, 4370, 5210, 6830)) * 0.15
    s = s * np.exp(-tt / 0.35) + S.hp(RNG.standard_normal(n), 6000) * np.exp(-tt / 0.12) * 0.5
    return s * vel

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; GATE_JAN = []
C_ARP = [(0, 300)]; C_LF = [(0, 500)]
def kick(t, v=1.0, faixa='bumbo'): ev(faixa, t, S.bumbo, v); KICKS.append(t)
def rufo(t0, t1, v=1.0, n=48):
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
def melodia(faixa, nome, bar, linha, fn, transp=0, vel=1.0, curta=None, **kw):
    for t, d, m in linha:
        ta = T(nome, bar, t); du = T(nome, bar, t + d) - ta
        ev(faixa, ta, fn, *((m + transp, du * 0.92, vel) if curta is None else (m + transp, vel, curta)), **kw)
def lead(nome, bar, linha, oitavas=(0, -12), vel=1.0):
    for o in oitavas: melodia('lead', nome, bar, linha, S.nota_lead, o, vel if o == 0 else vel * 0.5)

DROPS = ('drop1', 'drop2', 'drop3')
for s in SECOES:
    nome = s['nome']; G = s['grade']; n_b = len(G)
    for i in range(n_b):
        ts = G[i]; ac = s['acordes'][i]; fr = i / max(1, n_b - 1)
        for j in range(4):
            tb_ = ts[j]; dt = ts[j + 1] - tb_; c = ac[j // 2]; r = raiz(c)
            # --- bateria
            cheia = nome in DROPS or nome in ('riffA', 'refrao', 'riffB', 'acelera2') or (nome == 'outro' and i < 2) \
                or (nome == 'final' and i < 4) or (nome == 'acelera' and i >= 4)
            if nome == 'original' and i >= 4:
                kick(tb_, 0.3 + 0.3 * (i - 4) / 7, 'bumbof')
                if i >= 8: ev('chimbal', tb_ + dt / 2, S.chimbal, False, 0.25, pan=0.3)
            elif nome == 'ponte' or (nome == 'acelera' and i < 4):
                kick(tb_, 0.65 + 0.05 * i, 'bumbof'); ev('chimbal', tb_ + dt / 2, S.chimbal, False, 0.3, pan=0.3)
            elif nome in ('anacruse', 'verso2'):
                kick(tb_, 0.8); ev('aberto', tb_ + dt / 2, S.chimbal, True, 0.35, pan=-0.15)
            elif nome == 'riffC':
                kick(tb_, 0.4 + 0.4 * fr, 'bumbof' if i < 2 else 'bumbo')
                if i >= 2: ev('aberto', tb_ + dt / 2, S.chimbal, True, 0.3 + 0.15 * fr, pan=-0.15)
            elif cheia:
                forte = nome in DROPS
                kick(tb_, 1.0 if forte else 0.9)
                ev('aberto', tb_ + dt / 2, S.chimbal, True, 0.6 if forte else 0.45, pan=-0.15)
                if j % 2: ev('palma', tb_, S.palma, 1.0 if forte else 0.8)
                if forte or nome in ('refrao', 'riffB', 'final', 'acelera2'):
                    for q in range(4): ev('chimbal', tb_ + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
                if nome in ('drop2', 'drop3'): ev('ride', tb_, ride, 0.5 + (0.2 if j == 0 else 0), pan=0.35)
                if forte and i % 8 == 0 and j == 0: ev('pratos', tb_, S.prato, 0.8)
            elif nome == 'final' and i == 3:                        # "…consegue ser": bumbo em colcheias
                for q in range(2): kick(tb_ + q * dt / 2, 0.9)
            # --- baixo rolante (as 3 semicolcheias entre os bumbos)
            if cheia or nome in ('anacruse', 'verso2') or (nome == 'final' and i < 4) or (nome == 'riffC' and i >= 2):
                for q in (1, 2, 3): ev('baixo', tb_ + q * dt / 4, S.nota_baixo, em(r, 33), dt / 4 * 0.8, 0.9)
            if j == 0 and (nome in ('original', 'ponte') and i >= 4 or nome == 'acelera' and i < 4 or nome == 'verso3'):
                ev('sub', tb_, S.nota_baixo, em(r, 26), ts[4] - tb_, 0.7)
            # --- arpejo de semicolcheias (filtro automatizado)
            if nome != 'verso3' and not (nome == 'original' and i < 6):
                vs = voicing(c, 62); seq = vs + [vs[0] + 12]
                for q in range(4):
                    ev('arp', tb_ + q * dt / 4, S.nota_pluck, seq[(j * 4 + q) % len(seq)], 0.55, 0.12, pan=0.35 * (1 if q % 2 else -1))
            # --- harmonia por meio compasso
            if j % 2 == 0:
                d2 = ts[j + 2] - tb_; vs = voicing(c, 57)
                if nome in DROPS:
                    for m in vs + [vs[-1] + 12]: ev('gate', tb_, S.nota_pad, m, d2 * 0.99, 0.85, 0.01, 0.15)
                    GATE_JAN.append((tb_, ts[j + 2]))
                    if nome != 'drop1':
                        for k_, m in enumerate(voicing(c, 64, 3)): ev('coro', tb_, S.nota_coro, m, d2 * 0.95, 0.5, pan=(k_ - 1) * 0.5)
                    if nome == 'drop3' or nome == 'drop2' and i >= 4 or nome == 'drop1' and i >= 8:
                        ev('stab', tb_ + dt / 2, S.nota_pluck, voicing(c, 69)[0], 0.4, 0.08)
                elif not (nome == 'original' and i < 4):            # o violão sozinho: intocado
                    ev('pad', tb_, S.nota_pad, em(r, 45), d2, 0.6, 0.4, 1.2)
                    for m in vs: ev('pad', tb_, S.nota_pad, m, d2, 0.7, 0.4 if nome != 'verso3' else 0.8, 1.4)
                if nome == 'verso3':
                    for k_, m in enumerate(voicing(c, 50, 3)): ev('cordas', tb_, S.nota_arco, m + 12, d2 * 0.98, 0.7, pan=(k_ - 1) * 0.6)
                    for q, m in enumerate(voicing(c, 55) + [em(r, 67)]):
                        ev('piano', tb_ + q * dt / 2, piano, m, d2 - q * dt / 2, 0.55 - 0.05 * q, pan=-0.2)
                    ev('piano', tb_, piano, em(r, 38), d2, 0.6, pan=-0.2)
        # --- melodias (por compasso; o riff tem 2 compassos e começa no Dm7)
        if ac == R1 and i + 1 < n_b and s['acordes'][i + 1] == R2_:
            if nome in ('riffA', 'outro') or (nome == 'acelera' and i >= 4):
                melodia('pluck', nome, i, RIFF, S.nota_pluck, 0, 0.9, 0.2, pan=0.1)
            if nome == 'riffB':
                melodia('pluck', nome, i, RIFF, S.nota_pluck, 0, 0.9, 0.2, pan=0.1)
                melodia('leadf', nome, i, RIFF, S.nota_lead, -12, 0.7)
            if nome == 'riffC': melodia('piano', nome, i, RIFF, piano, 0, 0.7, pan=-0.2)
            if nome == 'drop1' and i < 8: lead(nome, i, RIFF)
            if nome == 'drop2' and i >= 2: lead(nome, i, RIFF, (0, -12, 12) if i >= 4 else (0, -12))
            if nome in ('acelera2', 'drop3'): lead(nome, i, RIFF, (0, -12, 12))
        if nome == 'drop1' and i == 8: lead(nome, i, LINHA_B)
    # --- efeitos e automação por seção
    T0, T1 = s['t0'], s['t1']
    if nome == 'original':
        C_ARP += [(T(nome, 6), 300), (T1, 700)]; ev('fx', T(nome, 3), S.subida, T(nome, 4) - T(nome, 3), 0.25)
    if nome == 'ponte': C_ARP += [(T1, 1100)]; ev('fx', T0, S.subida, T1 - T0, 0.4)
    if nome == 'acelera': C_ARP += [(T1, 4500)]; rufo(T(nome, 6), T1, 1.0, 40); ev('fx', T(nome, 4), S.subida, T1 - T(nome, 4), 0.6)
    if nome in DROPS: ev('fx', T0, S.impacto, 1.0); ev('pratos', T0, S.prato, 1.0); C_ARP += [(T0, 5000), (T1, 6000)]
    if nome == 'anacruse': C_ARP += [(T0, 900)]
    if nome == 'verso2': C_ARP += [(T1, 1200)]
    if nome == 'riffA': C_ARP += [(T1, 2200)]; ev('pratos', T0, S.prato, 0.5)
    if nome == 'refrao': C_ARP += [(T1, 2500)]
    if nome == 'riffB': C_ARP += [(T1, 3000)]; C_LF += [(T0, 600), (T1, 2500)]; ev('pratos', T0, S.prato, 0.6)
    if nome == 'verso3': ev('fx', T0, S.impacto, 0.6); ev('pratos', T0, S.prato, 0.5); C_ARP += [(T0, 500), (T1, 500)]
    if nome == 'riffC': C_ARP += [(T1, 1500)]; ev('fx', T(nome, 1), S.subida, T1 - T(nome, 1), 0.5)
    if nome == 'final':
        C_ARP += [(T_RESPIRA, 7000)]; rufo(T(nome, 2), T_RESPIRA, 1.0, 56); ev('fx', T0, S.subida, T_RESPIRA - T0, 1.0)
    if nome == 'acelera2': rufo(T(nome, 2), T1, 0.8, 40); ev('fx', T0, S.subida, T1 - T0, 0.6); C_ARP += [(T1, 7000)]
    if nome == 'drop3': ev('fx', T0, S.impacto, 1.0)
    if nome == 'outro': ev('pratos', T0, S.prato, 0.6); C_ARP += [(T0, 5000), (T1, 400)]
# o fim: um Ré menor por baixo do violão, que fica soando
for m in (38, 50, 57, 60, 65, 69): ev('pad', T_FIM + L_FIM - 0.15, S.nota_pad, m, 5.0, 0.6, 1.2, 4.0)
for m in (50, 57, 62, 65, 69): ev('piano', T_FIM + L_FIM - 0.05, piano, m, 5.0, 0.5, pan=-0.2)
C_ARP += [(DUR, 400)]; C_LF += [(DUR, 3000)]
KICKS.sort()
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for s in SECOES:
    bpm = 60 / ((s['t1'] - s['t0']) / (4 * len(s['grade'])))
    print(f'  {int(s["t0"] // 60)}:{s["t0"] % 60:04.1f}  {s["nome"]:9s} {len(s["grade"]):2d} c.  ~{bpm:.0f} bpm')
print(f'  {int(T_FIM // 60)}:{T_FIM % 60:04.1f}  fim (o violão)')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- render
NA = int(DUR * SR) + SR; TT = np.arange(NA) / SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=np.float32)
GATE = np.ones(NA, dtype=np.float32)
for k, (a, b) in enumerate(GATE_JAN):
    i0, i1 = int(a * SR), int(b * SR); x = (TT[i0:i1] - a) / (b - a) * 8
    GATE[i0:i1] = PADRAO[(x.astype(int) + 8 * (k % 2)) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(np.float32)
CALA = np.ones(NA, dtype=np.float32)
for a, b in SIL:
    i0, i1 = int(a * SR), int(b * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
iF = int(T_FIM * SR)
def X(nome, k=0): return SX[nome]['t0' if k == 0 else 't1']
VP = [(0, 0.35), (T('original', 4), 0.45), (T('original', 11), 0.6), (X('acelera'), 0.6), (X('acelera', 1), 0.85),
      (X('drop1'), 1.0), (X('drop1', 1) - 0.01, 1.0), (X('anacruse'), 0.72), (X('verso2', 1), 0.75), (X('riffA'), 0.78),
      (X('riffB', 1) - 0.01, 0.82), (X('verso3'), 0.55), (X('verso3', 1), 0.6), (X('riffC'), 0.6), (X('final'), 0.62),
      (T_RESPIRA, 0.8), (X('drop2') - 0.01, 0.9), (X('drop2'), 1.0), (X('drop3', 1) - 0.01, 1.0),
      (X('outro'), 0.85), (X('outro', 1), 0.5), (DUR, 0.5)]
MUDO = CALA * np.interp(TT, *zip(*VP)).astype(np.float32); MUDO[iF:] = 0     # o fim é só o violão (+ o acorde, à parte)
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
def cola(dst, x, t_grav0, t_grav1, faixa0):
    """copia x[t_grav0:t_grav1] (tempo da gravação) pra dst a partir de faixa0, com rampas de 10 ms"""
    a, b = int(t_grav0 * SR), int(t_grav1 * SR); y = x[a:b].copy(); nf = int(0.01 * SR)
    y[:nf] *= np.linspace(0, 1, nf)[:, None]; y[-nf:] *= np.linspace(1, 0, nf)[:, None]
    i = int(faixa0 * SR); k = min(len(y), NA - i); dst[i:i + k] += y[:k]

# --- a voz do Milton, 1:1: do verso 2 ao falsete, só nos blocos em que ele canta (cortes no silêncio, sem o vazamento)
print('voz…', flush=True)
vs_, _ = sf.read(str(DADOS / 'vocals.wav'), dtype='float32')
h = int(0.05 * SR); en = np.array([np.mean(vs_[i:i + h] ** 2) for i in range(0, len(vs_), h)])
def quieto(a, b): i, j = int(a * SR / h), int(b * SR / h); return (i + int(np.argmin(en[i:j]))) * h / SR + 0.025
voz = np.zeros((NA, 2), dtype=np.float32)
for s0, s1 in [(61, 101), (113, 137), (149, 189), (201, 225), (237, 269)]:
    q = tb(s0 + 1) - tb(s0)
    a = quieto(tb(s0) - 2.5 * q, tb(s0) - 0.6 * q); b = quieto(tb(s1) - 0.5 * q, tb(s1) + 2.0 * q)
    cola(voz, vs_, a, b, a + BASE_V)
voz = S.pico(S.hp(voz, 100), 3200, 3.5, 0.8)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1), 6).clip(1e-10))
ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz = (voz * np.minimum(2.0, (nv / ref) ** -0.4)[:, None]).astype(np.float32)
# contorno da voz → ducking (no verso 1, o stem de voz da gravação, que está dentro da mistura original)
cv = np.mean(voz ** 2, 1); i1 = int(X('ponte', 1) * SR); cv[:i1] += np.mean(vs_[:i1] ** 2, 1) * 0.5; del vs_
cont = np.sqrt(S.lp(cv.astype(np.float64), 6).clip(1e-10))[::441]
cont = np.clip(np.log10(cont / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(np.float32)
def duck(x, prof): return x * (1 - prof * DUCK_C)[:, None]
def sc(x, prof, solta=0.16): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
# --- a gravação: começo intocado (o violão sai na ponte) e o violão da intro no fim; o violão/cordas da banda (stem
# "other") baixinho por baixo, do verso 2 ao drop 2 (está no tempo: é a mesma gravação)
grav, _ = sf.read(str(DADOS / 'gravacao.wav'), dtype='float32')
gr = np.zeros((NA, 2), dtype=np.float32)
gr[:i1] = grav[:i1]; f0 = int(T('ponte', 1) * SR); gr[f0:i1] *= np.linspace(1, 0, i1 - f0)[:, None] ** 1.5
INTRO_G = np.float32(10 ** (5.0 / 20))                               # o violão da intro é ~10 dB mais baixo que o disco
iv = int(tb(16) * SR); gr[:iv] *= INTRO_G
fim = grav[:iv - int(0.02 * SR)].copy() * INTRO_G; fim[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))[:, None]
gr[iF:iF + len(fim)] += fim[:NA - iF]; del grav
outros, _ = sf.read(str(DADOS / 'other.wav'), dtype='float32')
banda = np.zeros((NA, 2), dtype=np.float32); cola(banda, outros, tb(57), tb(269) + 1.0, X('anacruse')); del outros

mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, pista=True):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db))
    if pista: x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
entra(gr, -13.0, 0.04, pista=False); del gr
entra(S.hp(banda, 180) * CALA[:, None], -24, 0.15, pista=False); del banda
voz = voz * np.float32(ganho_ref(voz, -12.5)); mix += voz
sala_voz = S.reverb(voz, seg=3.0, escuro=6500, pre=0.03) * np.float32(0.3); del voz      # ~10 dB abaixo da voz
entra(duck(sc(S.lp_var(S.hp(render('arp'), 200), curva(C_ARP), q=1.5), 0.45), 0.5), -22, 0.3)
entra(duck(sc(S.delay_pingpong(S.hp(render('pluck'), 200), 0.3, 0.35, corte=4500), 0.35), 0.4), -18, 0.35)
entra(duck(sc(render('pad'), 0.6), 0.5), -21, 0.5)
entra(duck(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], 0.45), -20, 0.35)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.4), -24, 0.7)
entra(duck(S.hp(render('cordas'), 150), 0.45), -22, 0.6)
entra(duck(render('piano'), 0.35), -21, 0.5)
entra(duck(S.hp(render('stab'), 300), 0.4), -24, 0.3)
entra(duck(sc(S.lp_var(S.hp(render('leadf'), 200), curva(C_LF), q=1.3), 0.3), 0.5), -19, 0.4)
entra(duck(sc(S.delay_pingpong(S.hp(render('lead'), 250), 0.36, 0.28, corte=5000), 0.4), 0.4), -16.5, 0.35)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.1), -18)
entra(sc(S.lp(render('sub'), 300), 0.4), -21)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 300), -18)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(render('ride'), -28, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -24, 0.2)
entra(S.lp(render('fx'), 9000), -23, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=3.5, escuro=7000, pre=0.03) * CALA[:, None], -19, pista=False); del envio
mix += sala_voz.astype(np.float32); del sala_voz
# tape stop nos 2 últimos tempos do drop 1: a fita desacelera até parar, e a gravação volta no tempo dela
a = int((T_FITA - 2 * Q) * SR); b = int(T_FITA * SR); vel = np.linspace(1, 0, b - a) ** 1.2
pos = a + np.cumsum(vel)
for ch in range(2): mix[a:b, ch] = np.interp(pos, np.arange(a, b), mix[a:b, ch])
mix[a:b] *= (np.linspace(1, 0, b - a) ** 0.6)[:, None]
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for s in SECOES: print(f'  {s["nome"]:9s} {db(s["t0"] + 0.02, s["t1"] - 0.02):6.1f} dB')
for a, b in SIL: print(f'  silêncio {a:6.1f} s {db(a + 0.05, b - 0.02):6.1f} dB')
print(f'  fim       {db(T_FIM, T_FIM + L_FIM):6.1f} dB')
