"""Clube da Esquina nº 2 COM A LETRA, na voz do Flávio Venturini — v2: as METRALHADORAS e os DROPS INSANOS.
Pedido depois da v1: "a parte do sonhos não ficou legal, tem que ser bem frenético e indo crescendo… aí aumenta a voz
como se ele tivesse gritando e repete SONHOS NÃO ENVELHECEM… aí a música vai acelerar e começar batidão… todas as
partes que repetem (gente gente gente, rio rio rio) vão ser drop insano… vai acelerar mais… dá uma remixada e volta
pras calmas". Então a faixa é a gravação (voz 1:1 na grade dela, 141 bpm) com TRÊS INSERÇÕES, uma em cada palavra que
a letra repete. Cada inserção: METRALHADORA da palavra (16 batidas: picotes a 1, ½, ¼, ⅛ de batida, subindo pela
escala até a 8ª, dobrados, abrindo no estéreo) → GRITO (a voz saturada, na cara, com sala enorme) → 1 batida de
silêncio → DROP INSANO (bumbo duro, acid, acordes-martelo, gate, o refrão no lead) NUM ANDAMENTO PRÓPRIO que acelera
→ tape stop → a gravação volta, calma, onde a frase acabou. A voz original nunca é esticada: nas inserções só entram
picotes e gritos colados inteiros; a grade das inserções é livre.
  A  "sonhos"  : 141 → 146 → drop 146 → 150 bpm; grito "SONHOS NÃO ENVELHECEM", depois "SONHOS" e o drop no "NÃO ENVELHECEM"
  B  "rio"     : 141 → 150 → drop 152 → 160; grito o "RIOOO" longo
  C  "gente"   : 141 → 156 → drop 160 → 170; grito "ENTÃO A GENTE" ×2 e "gente" picotado; o drop maior (96 batidas)
Uso: python arranjo_v2.py <saida.wav>"""
import json, pathlib, re, subprocess, sys, tempfile, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
SR = S.SR; RNG = np.random.default_rng(1972)
HARM = json.load(open(DADOS / 'harmonia.json'))
AFIN = HARM['afinacao']
_mtof = S.mtof
S.mtof = lambda m: _mtof(np.asarray(m, dtype=float) + AFIN)

# ---------------------------------------------------------------- partitura (o refrão, um tom abaixo do Milton)
def ler_partitura():
    tre = {}; atual = None
    for linha in open(DADOS / 'partitura.txt'):
        linha = linha.strip()
        if linha.startswith('#'): continue                           # (o '#' de dó# não é comentário)
        if linha.startswith('trecho:'): atual = tre.setdefault(linha.split(':', 1)[1].strip(), {})
        elif atual is not None and ':' in linha:
            k, v = linha.split(':', 1); atual[k.strip()] = [c.strip() for c in v.split('|')]
    return tre
NOMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def notas(compassos, escala=2.0, transp=-2):
    out = []; t = 0.0; ligada = False
    for c in compassos:
        for tok in c.split():
            nome, d = tok.rstrip('~').split(':'); d = float(d) * escala
            if nome != 'r':
                mm = re.match(r'([A-G])([#b]?)(-?\d)', nome)
                m = NOMES[mm[1]] + {'#': 1, 'b': -1, '': 0}[mm[2]] + 12 * (int(mm[3]) + 1) + transp
                if ligada and out and out[-1][2] == m: out[-1] = (out[-1][0], out[-1][1] + d, m)
                else: out.append((t, d, m))
            ligada = tok.endswith('~'); t += d
    return out
REFRAO = notas(ler_partitura()['A-fim']['voz'])                    # 32 batidas
ESC = [0, 2, 4, 5, 7, 9, 11, 12]

# ---------------------------------------------------------------- a gravação e a linha do tempo
BAT = np.array(json.load(open(DADOS / 'batidas.json'))['lisa'])
PER = float(np.median(np.diff(BAT[-40:])))
def tb(r):
    r = float(r)
    return float(np.interp(r, np.arange(len(BAT)), BAT)) if r <= len(BAT) - 1 else float(BAT[-1] + (r - len(BAT) + 1) * PER)
GRAV_DUR = sf.info(str(DADOS / 'gravacao.wav')).duration
R_BAT_FIM = len(BAT) - 1                                             # a bateria da gravação para aqui (~248 s)
B0 = 60 / (tb(149) - tb(148))                                        # o andamento da gravação (~141)
# r = onde a gravação para (a inserção entra), volta = onde ela recomeça; voz_fim = onde a voz é cortada (s da gravação)
INS = {'A': dict(r=148, volta=156, voz_fim=tb(146.0), met=(B0, B0 + 2), grito=(B0 + 2, 146), drop=(146, 150), n_grito=16, n_drop=64),
       'B': dict(r=304, volta=316, voz_fim=131.62, met=(B0, 146), grito=(146, 150), drop=(152, 160), n_grito=8, n_drop=64),
       'C': dict(r=428, volta=444, voz_fim=184.88, met=(B0, 148), grito=(148, 156), drop=(160, 170), n_grito=16, n_drop=96)}
GSEG = []; t = 0.0; r_cur = 0                                        # trechos da gravação: (r0, r1, início na faixa)
for nome, d in INS.items():
    GSEG.append((r_cur, d['r'], t)); t += tb(d['r']) - tb(r_cur)
    bpm = np.concatenate([np.linspace(*d['met'], 16), np.linspace(*d['grito'], d['n_grito']), [d['grito'][1]],
                          np.minimum(d['drop'][1], np.linspace(d['drop'][0], d['drop'][1], 32).tolist() + [d['drop'][1]] * (d['n_drop'] - 32))])
    d['B'] = t + np.concatenate([[0], np.cumsum(60 / bpm)]); d['iG'] = 16; d['iS'] = 16 + d['n_grito']; d['iD'] = d['iS'] + 1
    d['N'] = len(bpm); t = float(d['B'][-1]); r_cur = d['volta']
GSEG.append((r_cur, 10 ** 6, t))
DUR = t + GRAV_DUR - tb(r_cur) + 3.0
def tp(r):
    """batida da gravação → segundos na faixa (None se o trecho foi cortado)"""
    for r0, r1, t0 in GSEG:
        if r0 <= r < r1: return t0 + tb(r) - tb(r0)
    return None
def T(nome, k): d = INS[nome]; return float(np.interp(k, np.arange(len(d['B'])), d['B']))
SECOES = [('intro', 0, 64), ('verso1', 64, 112), ('sobe1', 112, 148), ('calma1', 156, 192), ('groove', 192, 224),
          ('refrao1', 224, 256), ('verso2', 256, 288), ('sobe2', 288, 304), ('calma2', 316, 352), ('refrao2', 352, 384),
          ('verso3', 384, 412), ('sobe3', 412, 428), ('refrao3', 444, R_BAT_FIM), ('final', R_BAT_FIM, R_BAT_FIM + 60)]
def secao(r):
    for nome, a, b in SECOES:
        if a <= r < b: return nome, (r - a) / max(1, b - a - 1)
    return None, 0.0
def harm(r):
    bl = HARM['blocos']; b = bl[min(max(0, int(r)) // 4, len(bl) - 1)]; return b['baixo'], b['classes']
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- instrumentos de fora do motor
def piano(m, dur, vel=1.0):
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
KICKS = []; GATE_JAN = []; SILS = []; FITAS = []
C_ARP = [(0, 300)]; C_LF = [(0, 500)]; VP = [(0, 0.45)]; VB = [(0, 1.0)]; VBX = [(0, 0.0)]
def kick(t, v=1.0, faixa='bumbo'): ev(faixa, t, S.bumbo_duro if faixa == 'bumbod' else S.bumbo, v); KICKS.append(t)
def rufo(t0, t1, v=1.0, n=48):
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
def degrau(lista, a, b, v):
    """um patamar de automação de a a b (rampas curtas nas bordas)"""
    lista += [(a + 0.02, v), (b - 0.02, v)]

# ---------------------------------------------------------------- a gravação: as partes calmas e os grooves
NIVEL = {'intro': (0.45, 1.0, 0.0), 'verso1': (0.55, 0.7, 0.0), 'sobe1': (0.62, 0.5, 0.0), 'calma1': (0.42, 1.0, 1.0),
         'groove': (0.68, 0.45, 0.0), 'refrao1': (0.72, 0.5, 0.0), 'verso2': (0.5, 0.9, 1.0), 'sobe2': (0.62, 0.55, 0.0),
         'calma2': (0.45, 1.0, 1.0), 'refrao2': (0.72, 0.5, 0.0), 'verso3': (0.66, 0.6, 0.0), 'sobe3': (0.7, 0.5, 0.0),
         'refrao3': (0.76, 0.55, 0.0), 'final': (0.5, 1.0, 1.0)}           # (pista, banda da gravação, baixo da gravação)
GL = [(0, 0.7)]                                                      # o volume geral: as calmas mais baixas, os drops no talo
GLOBAL = {'intro': 0.7, 'calma': 0.66, 'verso2': 0.7, 'final': 0.7, 'verso1': 0.8, 'groove': 0.82, 'refrao': 0.85,
          'verso3': 0.85, 'sobe': 0.9}
for nome, a, b in SECOES:
    ta, tz = tp(a), (tp(b - 1e-6) if b < R_BAT_FIM + 60 else DUR)
    p, bd, bx = NIVEL[nome]; degrau(VP, ta, tz, p); degrau(VB, ta, tz, bd); degrau(VBX, ta, tz, bx)
    degrau(GL, ta, tz, GLOBAL.get(nome, GLOBAL.get(nome.rstrip('0123456789'), 1.0)))
def batida(t, dt, r, nome, fr, baixo, cls, j):
    if nome == 'intro':
        if r % 2 == 0 or r >= 32: kick(t, 0.3 + 0.3 * r / 64, 'bumbof')
    elif nome.startswith('calma'):
        if fr > 0.5 and r % 2 == 0: kick(t, 0.35, 'bumbof')
    elif nome == 'verso2':
        if r >= 272: kick(t, 0.35, 'bumbof')
    elif nome.startswith('sobe'):
        kick(t, 0.75 + 0.25 * fr)
        ev('aberto', t + dt / 2, S.chimbal, True, 0.3 + 0.3 * fr, pan=-0.15)
        for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.2 + 0.25 * fr, pan=0.25)
    elif nome == 'final':
        return
    else:                                                            # verso1, groove, refrões, verso3
        kick(t, 0.85)
        ev('aberto', t + dt / 2, S.chimbal, True, 0.42, pan=-0.15)
        if j % 2 and nome != 'verso1': ev('palma', t, S.palma, 0.75)
        if nome.startswith('refrao'):
            for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.3 + (0.25 if q == 2 else 0), pan=0.25)
    rola = nome in ('verso1', 'groove', 'refrao1', 'refrao2', 'refrao3', 'verso3') or (nome.startswith('sobe') and fr >= 0.2)
    if rola:
        for q in (1, 2, 3): ev('baixo', t + q * dt / 4, S.nota_baixo, em(baixo, 33), dt / 4 * 0.8, 0.9)
    if not (nome in ('verso2', 'final') or nome.startswith('calma')) or (nome == 'verso2' and r >= 272) or (nome.startswith('calma') and fr > 0.5):
        seq = sorted(em(p, 60) for p in cls[:3]); seq = seq + [seq[0] + 12]
        for q in range(4):
            ev('arp', t + q * dt / 4, S.nota_pluck, seq[(j * 4 + q) % len(seq)], 0.5, 0.12, pan=0.35 * (1 if q % 2 else -1))
def harmonia_bloco(t, d4, r, nome, baixo, cls):
    vs = sorted(em(p, 55) for p in cls[:3])
    ev('pad', t, S.nota_pad, em(baixo, 43), d4, 0.6, 0.5, 1.4)
    for m in vs: ev('pad', t, S.nota_pad, m, d4, 0.7, 0.6 if nome in ('intro', 'verso2', 'final') or nome.startswith('calma') else 0.35, 1.5)
    if nome == 'verso2' or nome.startswith('calma'):
        for i_, m in enumerate(sorted(em(p, 48) for p in cls[:3])): ev('cordas', t, S.nota_arco, m + 12, d4 * 0.98, 0.6, pan=(i_ - 1) * 0.6)
    if nome == 'verso2' or (nome.startswith('calma') and r % 8 == 0):
        dt = d4 / 4
        for q, m in enumerate(vs + [em(cls[0], 67)]): ev('piano', t + q * dt, piano, m, d4 - q * dt, 0.5 - 0.05 * q, pan=-0.2)
        ev('piano', t, piano, em(baixo, 36), d4, 0.6, pan=-0.2)
for r in range(0, R_BAT_FIM + 60):
    nome, fr = secao(r)
    if nome is None: continue
    t = tp(r); dt = tb(r + 1) - tb(r); baixo, cls = harm(r)
    if r < R_BAT_FIM: batida(t, dt, r, nome, fr, baixo, cls, r % 4)
    if r % 4 == 0 and r < R_BAT_FIM and tp(r + 3) is not None: harmonia_bloco(t, tb(r + 4) - tb(r), r, nome, baixo, cls)
for m in (36, 48, 55, 59, 64, 67, 71): ev('fim', tp(R_BAT_FIM), S.nota_pad, m, DUR - 3 - tp(R_BAT_FIM), 0.55, 2.0, 4.0)
def melodia(faixa, r0, linha, fn, transp=0, vel=1.0, curta=None, **kw):
    for t_, d_, m in linha:
        ta = tp(r0 + t_); du = tb(r0 + t_ + d_) - tb(r0 + t_)
        if ta is None: continue
        ev(faixa, ta, fn, *((m + transp, du * 0.92, vel) if curta is None else (m + transp, vel, curta)), **kw)
melodia('leadf', 192, REFRAO, S.nota_lead, -12, 0.7)                               # groove: o refrão filtrado
melodia('pluck', 264, REFRAO, S.nota_pluck, -12, 0.7, 0.25, pan=0.1)                # verso 2: o refrão no pluck
melodia('pluck', 320, REFRAO, S.nota_pluck, -12, 0.55, 0.3, pan=-0.1)               # calma 2
C_LF += [(tp(192), 500), (tp(223), 5000), (tp(224), 500)]
ev('fx', 0.0, S.subida, tb(64), 0.3)
for r0, v in ((64, 0.5), (192, 0.7), (224, 0.7), (352, 0.7), (444, 0.6), (480, 0.7), (512, 0.7)): ev('pratos', tp(r0), S.prato, v)
C_ARP += [(tp(64), 400), (tp(112), 900), (tp(156), 300), (tp(176), 500), (tp(192), 2000), (tp(224), 3500), (tp(256), 1200),
          (tp(288), 1500), (tp(316), 300), (tp(340), 600), (tp(352), 3000), (tp(384), 2500), (tp(412), 2500),
          (tp(444), 2500), (tp(R_BAT_FIM), 3000), (tp(R_BAT_FIM + 8), 400)]

# ---------------------------------------------------------------- as INSERÇÕES: metralhadora → grito → silêncio → drop
INTENS = {'A': 0.8, 'B': 0.9, 'C': 1.0}
def insercao(nome):
    d = INS[nome]; iG, iS, iD, N = d['iG'], d['iS'], d['iD'], d['N']; I = INTENS[nome]
    def Tk(k): return T(nome, k)
    b0, c0 = harm(d['r'] - 4); vs0 = sorted(em(p, 55) for p in c0[:3])
    seq0 = sorted(em(p, 60) for p in c0[:3]); seq0 = seq0 + [seq0[0] + 12]
    # metralhadora (0–15): o bumbo dobrando com os picotes, a pista abrindo
    for i in range(16):
        t = Tk(i); dt = Tk(i + 1) - t; fr = i / 15; k_ = 1 if i < 8 else 2 if i < 12 else 4
        for q in range(k_): kick(t + q * dt / k_, 0.75 + 0.25 * fr)
        for q in range(4):
            ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.25 + 0.3 * fr, pan=0.25)
            ev('arp', t + q * dt / 4, S.nota_pluck, seq0[(i * 4 + q) % 4] + (12 if i >= 12 else 0), 0.55, 0.1, pan=0.35 * (1 if q % 2 else -1))
            ev('baixo', t + q * dt / 4, S.nota_baixo, em(b0, 33), dt / 4 * 0.8, 0.9) if q else None
    for m in [em(b0, 43)] + vs0: ev('pad', Tk(0), S.nota_pad, m, Tk(iS) - Tk(0), 0.8, 0.3, 0.2)
    rufo(Tk(4), Tk(16), 0.9, 64)
    # o grito: na primeira metade a pista some (só o acorde e o grito); na segunda o bumbo volta, 1 → 2 → 4 → 8 por batida
    ev('fx', Tk(iG), S.impacto, 1.0); ev('pratos', Tk(iG), S.prato, 1.0)
    for m in [em(b0, 36)] + [v + 12 for v in vs0]: ev('pad', Tk(iG), S.nota_pad, m, Tk(iS) - Tk(iG), 0.9, 0.01, 0.2)
    h = iG + (iS - iG) // 2
    for i in range(h, iS):
        t = Tk(i); dt = Tk(i + 1) - t; fr = (i - h) / max(1, iS - h - 1); k_ = 1 if fr < 0.25 else 2 if fr < 0.5 else 4 if fr < 0.75 else 8
        for q in range(k_): kick(t + q * dt / k_, 0.6 + 0.4 * fr, 'bumbod')
        for q in range(4): ev('baixo', t + q * dt / 4, S.nota_acid, em(b0, 36) + (12 if q == 2 else 0), dt / 4 * 0.7, 0.5 + 0.5 * fr, q == 0, 500 + 2500 * fr)
    rufo(Tk(h), Tk(iS), 1.0, 64); ev('fx', Tk(iG), S.subida, Tk(iS) - Tk(iG), 1.0)
    SILS.append((Tk(iS), Tk(iD)))
    # O DROP
    nd = N - iD; ACID = [0, 0, 12, 0, 7, 0, 12, 10]
    for k in range(nd):
        i = iD + k; t = Tk(i); dt = Tk(i + 1) - t; bb, cc = harm(128 + k % 32); j = k % 4; saida = k >= nd - 4
        vs = sorted(em(p, 55) for p in cc[:3]); seq = sorted(em(p, 60) for p in cc[:3]); seq = seq + [seq[0] + 12]
        kick(t, 1.0, 'bumbod')
        if saida: continue
        ev('aberto', t + dt / 2, S.chimbal, True, 0.6, pan=-0.15)
        for q in range(4):
            ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
            ev('arp', t + q * dt / 4, S.nota_pluck, seq[(k * 4 + q) % 4], 0.5, 0.11, pan=0.35 * (1 if q % 2 else -1))
            if q: ev('baixo', t + q * dt / 4, S.nota_baixo, em(bb, 33), dt / 4 * 0.8, 0.9)
            ev('acid', t + q * dt / 4, S.nota_acid, em(bb, 45) + ACID[(k * 4 + q) % 8], dt / 4 * 0.6, 0.6 + 0.4 * (q == 0),
               q == 0 and j % 2 == 0, 600 + 1800 * I * (0.5 + 0.5 * np.sin(2 * np.pi * k / 16)))
        if j % 2: ev('palma', t, S.palma, 1.0)
        if nome != 'A': ev('ride', t, ride, 0.5 + (0.2 if j == 0 else 0), pan=0.35)
        if j == 0:
            for m in vs + [vs[-1] + 12]: ev('gate', t, S.nota_pad, m, (Tk(i + 4) - t) * 0.99, 0.85, 0.01, 0.15)
            GATE_JAN.append((t, Tk(i + 4)))
            if nome != 'A':
                for i_, m in enumerate(sorted(em(p, 62) for p in cc[:3])): ev('coro', t, S.nota_coro, m, (Tk(i + 4) - t) * 0.95, 0.45, pan=(i_ - 1) * 0.5)
        if k % (8 if nome == 'A' else 4) == 0: ev('martelo', t, S.nota_martelo, [em(bb, 36)] + vs + [vs[-1] + 12], 0.9, dt * 0.9)
        if nome == 'C' and k % 4 == 2: ev('martelo', t + dt / 2, S.nota_martelo, vs + [vs[0] + 12], 0.6, dt * 0.4)
        if k % 16 == 0: ev('pratos', t, S.prato, 1.0)
        if k % 32 == 0: ev('fx', t, S.impacto, 1.0)
        if k % 32 >= 28: ev('caixa', t, S.caixa, 0.6); ev('caixa', t + dt / 2, S.caixa, 0.8)
    # o refrão no lead, na grade do drop (A entra depois do primeiro "não envelhecem")
    k0 = 16 if nome == 'A' else 0
    for o, v in ((0, 1.0), (-12, 0.5)) + (((12, 0.35),) if nome == 'C' else ()):
        for rep in range(k0, nd - 4, 32):
            for t_, d_, m in REFRAO:
                if rep + t_ >= nd - 4: break
                ta = Tk(iD + rep + t_); ev('lead', ta, S.nota_lead, m + o, (Tk(iD + rep + t_ + d_) - ta) * 0.92, v)
    FITAS.append((Tk(N - 4), Tk(N)))
    # automação
    degrau(VP, Tk(0), Tk(iG), 0.82); degrau(VP, Tk(iG), Tk(iS), 0.9); degrau(VP, Tk(iD), Tk(N), 1.0)
    degrau(VB, Tk(0), Tk(N), 0.0); degrau(VBX, Tk(0), Tk(N), 0.0)
    C_ARP.extend([(Tk(0), 900), (Tk(iG), 3000), (Tk(iS), 9000), (Tk(iD), 6000), (Tk(N - 4), 6000), (Tk(N), 300)])
for nome in INS: insercao(nome); degrau(GL, T(nome, 0), T(nome, INS[nome]['N']), 1.0)
KICKS.sort(); C_ARP.sort(); C_ARP.append((DUR, 400)); C_LF.append((DUR, 3000)); VP.append((DUR, 0.5))
VB.append((DUR, 1.0)); VBX.append((DUR, 1.0))
def mmss(t): return f'{int(t // 60)}:{t % 60:04.1f}'
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for n, a, b in SECOES: print(f'  {mmss(tp(a))}  {n:8s} R {a}–{b}')
for n, d in INS.items():
    print(f'  {mmss(T(n, 0))}  {n}: metralhadora; grito {mmss(T(n, d["iG"]))}; DROP {mmss(T(n, d["iD"]))} '
          f'({d["drop"][0]:.0f}→{d["drop"][1]:.0f} bpm, {d["n_drop"]} batidas); volta {mmss(T(n, d["N"]))}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- render (6 min não cabem na RAM daqui: cada faixa é
# processada só no trecho onde toca, os reverbs em blocos, e o mix e a sala ficam em arquivo no disco)
NA = int(DUR * SR) + SR; F32 = np.float32
TMP = pathlib.Path.home() / '.cache' / 'beatnator'; TMP.mkdir(parents=True, exist_ok=True)
def mm(nome): return np.lib.format.open_memmap(TMP / f'{nome}.npy', mode='w+', dtype=F32, shape=(NA, 2))
def tempos(sl=slice(0, NA)): return np.arange(sl.start, sl.stop) / SR
def curva(p, sl):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(tempos(sl), xs, np.log(ys))).astype(F32)
def linear(p, sl=slice(0, NA)): xs, ys = zip(*sorted(p)); return np.interp(tempos(sl), xs, ys).astype(F32)
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=F32)
GATE = np.ones(NA, dtype=F32)
for k, (a, b) in enumerate(GATE_JAN):
    i0, i1 = int(a * SR), int(b * SR); x = (np.arange(i0, i1) / SR - a) / (b - a) * 8
    GATE[i0:i1] = PADRAO[(x.astype(int) + 8 * (k % 2)) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(F32)
CALA = np.ones(NA, dtype=F32)
for a, b in SILS:
    i0, i1 = int(a * SR), int(b * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
MUDO = CALA * linear(VP)
def render(nome):
    x = np.zeros((NA, 2), dtype=F32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        y = np.asarray(fn(*args), dtype=F32)
        if y.ndim == 2: i = int(t0 * SR); k = min(len(y), NA - i); x[i:i + k] += y[:k] * g
        else: S.somar(x, y, t0, pan, g)
    return x
def trecho_ativo(x, cauda=1.0):
    a = np.flatnonzero(np.abs(x).max(1) > 1e-7)
    if not len(a): return None
    return slice(max(0, a[0] - SR // 10), min(NA, a[-1] + int(cauda * SR)))
def ganho_ref(x, ref_db):
    k = int(0.1 * SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def rampa(y, ms=10):
    nf = int(ms / 1000 * SR); nf = min(nf, len(y) // 2); y = y.copy()
    if nf: y[:nf] *= np.linspace(0, 1, nf)[:, None]; y[-nf:] *= np.linspace(1, 0, nf)[:, None]
    return y
def cola(dst, y, t0, g=1.0, pan=0.0):
    i = int(round(t0 * SR)); k = min(len(y), NA - i)
    if k > 0: dst[i:i + k] += y[:k] * F32(g) * np.array([1 - pan, 1 + pan], dtype=F32)
def na_faixa(x, voz=False):
    """o stem nos trechos da gravação que ficaram (a voz cortada onde a inserção toma a palavra)"""
    y = np.zeros((NA, 2), dtype=F32); fins = {d['r']: d['voz_fim'] for d in INS.values()}
    for r0, r1, t0 in GSEG:
        a = tb(r0); b = (fins[r1] if voz else tb(r1)) if r1 in fins else len(x) / SR
        cola(y, rampa(x[int(a * SR):int(b * SR)], 8), t0)
    return y
_cache = {}
def transpor(y, semitons):
    """muda a altura sem mudar a duração (rubberband via ffmpeg, formante preservado)"""
    if semitons == 0: return y
    chave = (y.shape, float(np.sum(y[::97])), semitons)
    if chave in _cache: return _cache[chave]
    with tempfile.TemporaryDirectory() as d:
        sf.write(f'{d}/a.wav', y, SR)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{d}/a.wav', '-af',
                        f'rubberband=pitch={2 ** (semitons / 12):.6f}:formant=preserved:transients=crisp', f'{d}/b.wav'], check=True)
        z, _ = sf.read(f'{d}/b.wav', dtype='float32')
    z = z[:len(y)] if len(z) >= len(y) else np.concatenate([z, np.zeros((len(y) - len(z), 2), F32)])
    _cache[chave] = z; return z
def gritar(y):
    """a voz na cara: realce, saturação, a 8ª de baixo por baixo"""
    y = S.pico(S.hp(y.astype(np.float64), 160), 3000, 5.0, 0.8); pk = np.percentile(np.abs(y), 99.7) + 1e-9
    y = np.tanh(2.6 * y / pk).astype(F32)
    return y + 0.3 * transpor(y, -12)
def reverb_em(dst, x, ganho, seg=3.5, pre=0.03, escuro=7000, bloco=30):
    """reverb em blocos (overlap-add) somado direto em dst, com o silêncio dos SILS respeitado depois (ver cala_em)"""
    from scipy.signal import oaconvolve
    n = int(seg * SR); tt = np.arange(n) / SR
    ir = RNG.standard_normal((n, 2)) * np.exp(-tt / (seg / 6.9))[:, None]; ir = S.lp(ir, escuro)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir]) / np.sqrt(np.sum(ir ** 2) / 2); ir = (ir * ganho).astype(F32)
    B = int(bloco * SR)
    for i0 in range(0, NA, B):
        xb = np.asarray(x[i0:i0 + B])
        if not np.any(xb): continue
        for c in range(2):
            y = oaconvolve(xb[:, c], ir[:, c]).astype(F32); k = min(len(y), NA - i0); dst[i0:i0 + k, c] += y[:k]
def delay32(x, atraso, retorno=0.45, repeticoes=6, corte=3500):
    y = x.copy(); d = int(atraso * SR); eco = x
    for k in range(1, repeticoes + 1):
        eco = (S.lp(eco, corte) * retorno).astype(F32)
        if d * k < len(x): y[d * k:] += eco[:len(x) - d * k][:, ::-1] if k % 2 else eco[:len(x) - d * k]
    return y

# --- a voz do Flávio, as metralhadoras e os gritos
print('voz…', flush=True)
vg, _ = sf.read(str(DADOS / 'vocals.wav'), dtype='float32')
def seg(s0, s1, ms=12): return rampa(vg[int(s0 * SR):int(s1 * SR)].copy(), ms)
chops = np.zeros((NA, 2), dtype=F32); grito = np.zeros((NA, 2), dtype=F32)
PAL = {'A': [seg(tb(143.1), tb(145.5)), seg(tb(147.35), tb(149.0))], 'B': [seg(131.66, 132.30)], 'C': [seg(184.90, 185.40)]}
def metralhadora(nome, k0, k1, taxas, st0=0, st1=12, g0=0.55, g1=1.0):
    """picotes da palavra de k0 a k1 (batidas da inserção); taxas: picotes por batida em cada parte do trecho"""
    clips = PAL[nome]; n = 0
    for i in range(k0, k1):
        fr_i = (i - k0) / (k1 - k0); taxa = taxas[min(len(taxas) - 1, int(fr_i * len(taxas)))]
        for q in range(taxa):
            pos = i + q / taxa; fr = (pos - k0) / (k1 - k0)
            st = int(round(st0 + (st1 - st0) * ESC[min(7, int(fr * 8))] / 12)); t = T(nome, pos); du = T(nome, pos + 1 / taxa) - t
            clip = clips[n % len(clips)] if taxa == 1 else clips[-1]; n += 1
            y = rampa(transpor(clip, st)[:int(du * SR * 0.92)], 5)
            pan = (0.4 * fr if n % 2 else -0.4 * fr) if taxa > 1 else 0.0; g = g0 + (g1 - g0) * fr
            cola(chops, y, t, g, pan)
            if fr >= 0.5: cola(chops, rampa(transpor(clip, st - 12)[:len(y)], 5), t, 0.35 * g, -pan)
            if fr >= 0.75: cola(chops, rampa(transpor(clip, st + 12)[:len(y)], 5), t, 0.2 * g, pan)
for nome in INS: metralhadora(nome, 0, 16, [1, 2, 4, 8])
# A: "SONHOS NÃO ENVELHECEM" gritado; "SONHOS" de novo e o "so-so-so" subindo; silêncio; o DROP no "NÃO ENVELHECEM"
d = INS['A']; FRASE = gritar(seg(tb(147.35), tb(154.8))); NAO = gritar(seg(tb(149.05), tb(154.8)))
cola(grito, FRASE, T('A', 16)); cola(grito, gritar(seg(tb(147.35), tb(149.05))), T('A', 24))
metralhadora('A', 26, 32, [2, 4, 8], 5, 12, 0.7, 1.0)
for k in (0, 32): cola(grito, NAO, T('A', d['iD'] + k) - (tb(149.25) - tb(149.05)))
# B: o "RIOOO" longo gritado; no drop: "RIO! RIO! RIOOO"
d = INS['B']; RIO = gritar(PAL['B'][0]); RIOOO = gritar(seg(133.50, 136.70))
cola(grito, RIOOO, T('B', 16))
for k in (0, 32):
    cola(grito, RIO, T('B', d['iD'] + k)); cola(grito, RIO, T('B', d['iD'] + k + 1)); cola(grito, RIOOO, T('B', d['iD'] + k + 2), 0.9)
# C: "ENTÃO A GENTE" ×2 gritado, "gente" picotado subindo; no drop: "GENTE! GENTE-GENTE!" e "então a GENTE" de novo
d = INS['C']; ENTAO = gritar(seg(183.78, 185.30)); GENTE = gritar(PAL['C'][0]); off = 184.92 - 183.78
cola(grito, ENTAO, T('C', 16)); cola(grito, ENTAO, T('C', 20))
metralhadora('C', 24, 32, [2, 4, 8, 8], 2, 12, 0.7, 1.0)
for k in (0, 48):
    cola(grito, GENTE, T('C', d['iD'] + k)); cola(grito, GENTE, T('C', d['iD'] + k + 1)); cola(grito, GENTE, T('C', d['iD'] + k + 1.5))
for k in (30, 62, 94): cola(grito, ENTAO, T('C', d['iD'] + k) - off, 0.9)
_cache.clear()
voz = na_faixa(vg, voz=True); del vg
voz = S.pico(S.hp(voz, 100), 3000, 3.0, 0.8).astype(F32)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1), 6).clip(1e-10))
ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz *= np.minimum(2.0, (nv / ref) ** -0.4).astype(F32)[:, None]; del nv
chops = np.tanh(1.3 * chops / (np.percentile(np.abs(chops), 99.9) + 1e-9)).astype(F32)
voz *= F32(ganho_ref(voz, -12.0)); chops *= F32(ganho_ref(chops, -12.5)) * CALA[:, None]
grito *= F32(ganho_ref(grito, -10.5)) * CALA[:, None]
e = np.mean(voz ** 2, 1) + np.mean(chops ** 2, 1) + np.mean(grito ** 2, 1)
cont = np.sqrt(S.lp(e.astype(np.float64), 6).clip(1e-10))[::441]; del e
ref2 = np.percentile(cont[cont > 0.05 * cont.max()], 70)
cont = np.clip(np.log10(cont / ref2 + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(F32)
mix = mm('mix'); sala = mm('sala')
mix += voz; reverb_em(sala, voz, 0.3, seg=3.0, escuro=6500, pre=0.04); del voz
mix += chops; mix += grito
grito += 0.6 * chops; del chops
reverb_em(sala, grito, 0.4, seg=4.5, pre=0.02)
sl = trecho_ativo(grito, 3.0); sala[sl] += 0.25 * delay32(grito[sl], 3 * 60 / 150, 0.4, corte=4000); del grito

print('faixas…', flush=True)
envio = mm('envio')
def entra(nome, proc, ref_db, rev=0.0, pista=True, x=None):
    """renderiza a faixa, processa só o trecho onde ela toca (proc(x, sl)), e soma no mix (e no envio da sala)"""
    x = render(nome) if x is None else x; sl = trecho_ativo(x, 4.0)
    if sl is None: return
    y = np.asarray(proc(x[sl], sl), dtype=F32); del x
    y *= F32(ganho_ref(y, ref_db))
    if pista: y *= MUDO[sl, None]
    mix[sl] += y
    if rev: envio[sl] += F32(rev) * y
def duck(x, prof, sl): return x * (1 - prof * DUCK_C[sl])[:, None]
def sc(x, prof, sl, solta=0.12): return S.sidechain(x, [k - sl.start / SR for k in KICKS if k >= sl.start / SR], prof, solta).astype(F32)
x, _ = sf.read(str(DADOS / 'other.wav'), dtype='float32'); banda = na_faixa(x); del x
entra(None, lambda x, sl: S.hp(x, 150) * linear(VB, sl)[:, None], -20, 0.15, pista=False, x=banda); del banda
x, _ = sf.read(str(DADOS / 'bass.wav'), dtype='float32'); bx = na_faixa(x); del x
entra(None, lambda x, sl: x * linear(VBX, sl)[:, None], -22, pista=False, x=bx); del bx
entra('arp', lambda x, sl: duck(sc(S.lp_var(S.hp(x, 200), curva(C_ARP, sl), q=1.5), 0.45, sl), 0.4, sl), -22, 0.3)
entra('pluck', lambda x, sl: duck(sc(delay32(S.hp(x, 200).astype(F32), 3 * PER, 0.35, corte=4500), 0.35, sl), 0.4, sl), -20, 0.35)
entra('pad', lambda x, sl: duck(sc(x, 0.55, sl), 0.4, sl), -21, 0.5)
entra('gate', lambda x, sl: duck(sc(S.hp(x, 150), 0.35, sl) * GATE[sl, None], 0.35, sl), -20, 0.35)
entra('coro', lambda x, sl: sc(S.hp(S.formante_aah(x), 200), 0.4, sl), -24, 0.7)
entra('cordas', lambda x, sl: duck(S.hp(x, 150), 0.4, sl), -22, 0.6)
entra('piano', lambda x, sl: duck(x, 0.3, sl), -21, 0.5)
entra('martelo', lambda x, sl: duck(sc(S.hp(x, 120), 0.5, sl), 0.3, sl), -17, 0.3)
entra('acid', lambda x, sl: duck(sc(S.hp(x, 90), 0.6, sl, 0.1), 0.3, sl), -19, 0.15)
entra('leadf', lambda x, sl: duck(sc(S.lp_var(S.hp(x, 200), curva(C_LF, sl), q=1.3), 0.3, sl), 0.4, sl), -19, 0.4)
entra('lead', lambda x, sl: duck(sc(delay32(S.hp(x, 250).astype(F32), 3 * 60 / 155, 0.28, corte=5000), 0.4, sl), 0.3, sl), -16.5, 0.35)
entra('baixo', lambda x, sl: sc(S.lp(x, 2500), 0.85, sl, 0.08), -18)
entra('bumbo', lambda x, sl: x, -15)
entra('bumbod', lambda x, sl: x, -13.5)
entra('bumbof', lambda x, sl: S.lp(x, 300), -18)
entra('palma', lambda x, sl: x, -20, 0.2)
entra('chimbal', lambda x, sl: x, -28)
entra('aberto', lambda x, sl: x, -26, 0.1)
entra('ride', lambda x, sl: x, -27, 0.1)
entra('caixa', lambda x, sl: x, -20, 0.2)
entra('pratos', lambda x, sl: x, -23, 0.2)
entra('fx', lambda x, sl: S.lp(x, 9000), -22, 0.2)
entra('fim', lambda x, sl: x, -22, 0.5, pista=False)
print('sala…', flush=True)
k = int(0.1 * SR); en = np.array([np.mean(np.asarray(envio[i:i + k]) ** 2) for i in range(0, NA, k)])
g_env = 10 ** (-19 / 20) / (np.sqrt(np.mean(en[en > 0.01 * en.max()])) + 1e-12)
reverb_em(sala, envio, g_env, seg=3.5, escuro=7000, pre=0.03); del envio
B = 30 * SR
for i0 in range(0, NA, B): mix[i0:i0 + B] += sala[i0:i0 + B] * CALA[i0:i0 + B, None]
del sala
for a, b in FITAS:                                                   # o tape stop no fim de cada drop: volta pras calmas
    i0, i1 = int(a * SR), int(b * SR); mix[i0:i1] = S.fita_parando(np.asarray(mix[i0:i1], dtype=np.float64), (i1 - i0) / SR)
del GATE, MUDO, DUCK_C
# master (o mesmo do motor, por canal, pra caber)
out = np.empty((NA, 2), dtype=F32)
for c in range(2): out[:, c] = S.hp(np.asarray(mix[:, c], dtype=np.float64), 28)
del mix
out *= linear(GL + [(DUR, 0.7)])[:, None]
nivel = np.sqrt(S.lp(np.mean(out ** 2, 1).astype(np.float64), 8).clip(1e-9))
out *= np.minimum(1, (nivel / (np.percentile(nivel, 90) + 1e-9)) ** -0.35).astype(F32)[:, None]; del nivel
out /= F32(np.max(np.abs(out)) + 1e-9); out = (np.tanh(1.3 * out) / np.tanh(1.3)).astype(F32)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767 * 0.9).astype(np.int16).tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s')
for f in TMP.glob('*.npy'): f.unlink()
def db(a, b): return 10 * np.log10(np.mean(out[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:8s} {db(tp(a) + 0.02, (tp(b - 1e-6) or DUR) - 0.02):6.1f} dB')
for n, d in INS.items():
    print(f'  {n}: metralhadora {db(T(n, 0), T(n, 16)):6.1f}  grito {db(T(n, 16), T(n, d["iS"])):6.1f}  '
          f'silêncio {db(T(n, d["iS"]) + 0.03, T(n, d["iD"]) - 0.02):6.1f}  DROP {db(T(n, d["iD"]), T(n, d["N"] - 4)):6.1f} dB')
