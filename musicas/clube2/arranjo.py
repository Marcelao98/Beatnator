"""Clube da Esquina nº 2 (Milton Nascimento / Lô Borges, Clube da Esquina, 1972) como VOCAL TRANCE, com o vocalise do
Milton da gravação original por cima — a faixa inteira segue a gravação, 1:1 (lição da Tudo Que Você Podia Ser).
O pulso da gravação é 152 colcheias por minuto, firme (tempograma), num 4/4 lento a ♩ = 76 (acentos com período de
8 batidas, nada de ternário) → trance a 152 bpm com o bumbo em cada colcheia da banda: o vocalise flutua em meio-tempo
por cima, como num vocal trance. Um compasso da gravação = 8 batidas = 2 compassos da pista.
Afinação: a fita está ~25 cents acima do lá 440 → todos os synths sobem 0,26 semitom.
Harmonia: dados/harmonia.json (harmonia.py): o croma da própria orquestra de 4 em 4 batidas, em Ré maior — os pads
tocam o que a orquestra toca. A melodia do lead nos trechos sem voz = o refrão do vocalise ("lá–si–dó#–lá–fá#…"),
da partitura do Retronator (dados/partitura.txt, trecho A-fim; 1 semínima da partitura = 2 batidas).
Forma (em batidas da gravação; t = dados/batidas.json):
  0 intro (orquestra + pulso abafado) → 24 1ª frase → 64 2ª frase (o bumbo de verdade, baixo rolante) → 92 build →
  128 SILÊNCIO: o "lá–si" do Milton sozinho → 132 DROP 1 no refrão (o dó#) → 160 a parte A (a voz manda) →
  240 breakdown (orquestra, piano, o refrão no pluck) → 288 build → 320 silêncio + "lá–si" → 324 DROP 2 no refrão
  e o refrão no lead → 392 a subida do Milton = build 3 → 428 DROP 3 no dó# agudo → a nota longa (482–512) →
  o último refrão (512–532) → outro (o refrão no lead, a pista saindo) → um Ré maior com sétima.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, re, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
SR = S.SR; RNG = np.random.default_rng(1972)
HARM = json.load(open(DADOS / 'harmonia.json'))
AFIN = HARM['afinacao']
_mtof = S.mtof
S.mtof = lambda m: _mtof(np.asarray(m, dtype=float) + AFIN)          # todos os synths na afinação da fita

# ---------------------------------------------------------------- partitura (o refrão do vocalise)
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
def notas(compassos, escala=2.0):
    out = []; t = 0.0; ligada = False
    for c in compassos:
        for tok in c.split():
            nome, d = tok.rstrip('~').split(':'); d = float(d) * escala
            if nome != 'r':
                mm = re.match(r'([A-G])([#b]?)(-?\d)', nome)
                m = NOMES[mm[1]] + {'#': 1, 'b': -1, '': 0}[mm[2]] + 12 * (int(mm[3]) + 1)
                if ligada and out and out[-1][2] == m: out[-1] = (out[-1][0], out[-1][1] + d, m)
                else: out.append((t, d, m))
            ligada = tok.endswith('~'); t += d
    return out
P = ler_partitura()
REFRAO = notas(P['A-fim']['voz'])                                   # 4 compassos da partitura = 32 batidas

# ---------------------------------------------------------------- tempo e forma (batidas da gravação)
BAT = np.array(json.load(open(DADOS / 'batidas.json'))['lisa'])
PER = float(np.median(np.diff(BAT[-40:])))
def tb(k):
    k = float(k)
    return float(np.interp(k, np.arange(len(BAT)), BAT)) if k <= len(BAT) - 1 else float(BAT[-1] + (k - len(BAT) + 1) * PER)
K_VOZ = 534                                                          # a gravação acaba (a voz) aqui
K_FIM = 600                                                          # o outro vai até aqui (64 batidas depois)
SECOES = [('intro', 0, 24), ('frase1', 24, 64), ('frase2', 64, 92), ('build1', 92, 128), ('sil1', 128, 132),
          ('drop1', 132, 160), ('parteA', 160, 240), ('break', 240, 288), ('build2', 288, 320), ('sil2', 320, 324),
          ('drop2', 324, 392), ('subida', 392, 427), ('sil3', 427, 428), ('drop3', 428, K_VOZ), ('outro', K_VOZ, K_FIM)]
def secao(k):
    for nome, a, b in SECOES:
        if a <= k < b: return nome, (k - a) / max(1, b - a - 1)
    return 'fim', 1.0
def K(nome, ponta=0): return next(a if ponta == 0 else b for n, a, b in SECOES if n == nome)
def harm(k):
    bl = HARM['blocos']; j = min(int(k) // 4, len(bl) - 1)
    if k >= K_VOZ: j = (K(*('drop3',)) // 4) + ((int(k) - K_VOZ) // 4) % 8     # o outro repete o começo do drop 3
    return bl[j]['baixo'], bl[j]['classes']
def em(pc, lo): return lo + (pc - lo) % 12
DUR = tb(K_FIM) + 8.0
SILS = [(tb(a), tb(b)) for n, a, b in SECOES if n.startswith('sil')]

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
def rufo(k0, k1, v=1.0, n=48):
    t0, t1 = tb(k0), tb(k1)
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
def melodia(faixa, k0, linha, fn, transp=0, vel=1.0, curta=None, ate=None, **kw):
    for t, d, m in linha:
        if ate is not None and k0 + t >= ate: break
        ta = tb(k0 + t); du = tb(k0 + t + d) - ta
        ev(faixa, ta, fn, *((m + transp, du * 0.92, vel) if curta is None else (m + transp, vel, curta)), **kw)
DROPS = ('drop1', 'drop2', 'drop3')
for k in range(K_FIM):
    nome, fr = secao(k); t = tb(k); dt = tb(k + 1) - t
    baixo, cls = harm(k); drop = nome in DROPS
    if nome.startswith('sil'): continue
    j = k % 4                                                        # tempo dentro do compasso da pista
    # --- bateria (o bumbo em cada colcheia da gravação)
    if nome in ('intro', 'frase1'):
        if nome == 'frase1' or k % 2 == 0: kick(t, 0.35 + 0.35 * (k / 64), 'bumbof')
        if nome == 'frase1' and k >= 40: ev('chimbal', t + dt / 2, S.chimbal, False, 0.25, pan=0.3)
    elif nome == 'break':
        if k >= 272: kick(t, 0.3 + 0.4 * (k - 272) / 15, 'bumbof')
    elif nome in ('build1', 'build2', 'subida'):
        kick(t, 0.7 + 0.3 * fr, 'bumbof' if fr < 0.3 else 'bumbo')
        ev('aberto', t + dt / 2, S.chimbal, True, 0.3 + 0.3 * fr, pan=-0.15)
        if fr > 0.75: kick(t + dt / 2, 0.6 + 0.3 * fr)
    elif nome == 'outro' and k >= K_VOZ + 32:
        if k < K_VOZ + 48: kick(t, 0.8 - 0.4 * (k - K_VOZ - 32) / 16, 'bumbof')
    else:
        kick(t, 1.0 if drop else 0.85)
        ev('aberto', t + dt / 2, S.chimbal, True, 0.6 if drop else 0.42, pan=-0.15)
        if j % 2: ev('palma', t, S.palma, 1.0 if drop else 0.75)
        if drop or nome in ('outro',) or (nome == 'parteA' and k >= 200):
            for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
        if nome in ('drop2', 'drop3'): ev('ride', t, ride, 0.5 + (0.2 if j == 0 else 0), pan=0.35)
        if drop and (k - K(nome)) % 32 == 0: ev('pratos', t, S.prato, 0.8)
    # --- baixo rolante (3 semicolcheias entre os bumbos)
    rola = drop or nome in ('frase2', 'parteA', 'outro') and not (nome == 'outro' and k >= K_VOZ + 32) \
        or (nome in ('build1', 'build2', 'subida') and fr >= 0.3)
    if rola:
        for q in (1, 2, 3): ev('baixo', t + q * dt / 4, S.nota_baixo, em(baixo, 33), dt / 4 * 0.8, 0.9)
    if k % 4 == 0 and nome in ('intro', 'frase1', 'break'):
        ev('sub', t, S.nota_baixo, em(baixo, 26), tb(k + 4) - t, 0.7)
    # --- arpejo de semicolcheias (filtro automatizado)
    if nome != 'break' or k >= 256:
        seq = sorted(em(p, 62) for p in cls[:3]); seq = seq + [seq[0] + 12]
        for q in range(4):
            ev('arp', t + q * dt / 4, S.nota_pluck, seq[(j * 4 + q) % len(seq)], 0.5, 0.12, pan=0.35 * (1 if q % 2 else -1))
    # --- harmonia por meio compasso da gravação (4 batidas)
    if k % 4 == 0:
        d4 = tb(k + 4) - t; vs = sorted(em(p, 57) for p in cls[:3])
        if drop:
            for m in vs + [vs[-1] + 12]: ev('gate', t, S.nota_pad, m, d4 * 0.99, 0.85, 0.01, 0.15)
            GATE_JAN.append((t, tb(k + 4)))
            if nome != 'drop1':
                for i_, m in enumerate(sorted(em(p, 64) for p in cls[:3])): ev('coro', t, S.nota_coro, m, d4 * 0.95, 0.45, pan=(i_ - 1) * 0.5)
        else:
            ev('pad', t, S.nota_pad, em(baixo, 45), d4, 0.6, 0.5, 1.4)
            for m in vs: ev('pad', t, S.nota_pad, m, d4, 0.7, 0.6 if nome in ('intro', 'break') else 0.35, 1.5)
        if nome == 'break':
            for i_, m in enumerate(sorted(em(p, 50) for p in cls[:3])): ev('cordas', t, S.nota_arco, m + 12, d4 * 0.98, 0.7, pan=(i_ - 1) * 0.6)
            for q, m in enumerate(vs + [em(cls[0], 69)]): ev('piano', t + q * dt, piano, m, d4 - q * dt, 0.5 - 0.05 * q, pan=-0.2)
            ev('piano', t, piano, em(baixo, 38), d4, 0.6, pan=-0.2)
        if drop and k % 8 == 4: ev('stab', t, S.nota_pluck, em(cls[0], 69), 0.4, 0.08)

# --- melodias: o refrão nos trechos sem voz
melodia('pluck', 256, REFRAO, S.nota_pluck, -12, 0.8, 0.25, pan=0.1)                 # breakdown: o refrão no pluck
melodia('leadf', 288, REFRAO, S.nota_lead, -12, 0.7, ate=320)                        # build 2: o refrão filtrado
for k0 in (344, 376):                                                                # drop 2: o refrão no lead
    for o, v in ((0, 1.0), (-12, 0.5)): melodia('lead', k0, REFRAO, S.nota_lead, o, v, ate=392)
for k0 in (K_VOZ + 2, K_VOZ + 34):  # (536 e 568: alinhados no compasso da gravação)                                                   # outro: o refrão no lead, depois no pluck
    if k0 == K_VOZ + 2:
        for o, v in ((0, 1.0), (-12, 0.5)): melodia('lead', k0, REFRAO, S.nota_lead, o, v)
    else: melodia('pluck', k0, REFRAO, S.nota_pluck, -12, 0.8, 0.3, pan=0.1)

# --- efeitos e automação
ev('fx', tb(0), S.subida, tb(24) - tb(0), 0.3)
C_ARP += [(tb(24), 400), (tb(64), 900), (tb(92), 1500), (tb(127), 8000), (tb(132), 5000), (tb(160), 5500), (tb(161), 2200),
          (tb(240), 1800), (tb(256), 500), (tb(288), 900), (tb(319), 8000), (tb(324), 5000), (tb(392), 6000), (tb(393), 1200),
          (tb(426), 8000), (tb(428), 5000), (tb(K_VOZ), 6000), (tb(K_FIM), 500)]
C_LF += [(tb(288), 400), (tb(319), 7000)]
rufo(112, 128, 1.0); ev('fx', tb(92), S.subida, tb(128) - tb(92), 0.6)
rufo(304, 320, 1.0); ev('fx', tb(288), S.subida, tb(320) - tb(288), 0.8)
rufo(410, 427, 1.0, 64); ev('fx', tb(392), S.subida, tb(427) - tb(392), 1.0)
for k0, v in ((132, 1.0), (324, 1.0), (428, 1.0), (240, 0.6), (64, 0.5)):
    ev('fx', tb(k0), S.impacto, v); ev('pratos', tb(k0), S.prato, v)
ev('pratos', tb(160), S.prato, 0.6); ev('pratos', tb(512), S.prato, 0.9); ev('fx', tb(512), S.impacto, 0.7)
# o fim: Ré com sétima maior, soando
T_FIM = tb(K_FIM)
for m in (38, 50, 57, 61, 66, 69, 73): ev('fim', T_FIM, S.nota_pad, m, 5.0, 0.65, 0.05, 4.0)
for m in (50, 57, 62, 66, 69, 73): ev('piano', T_FIM, piano, m, 5.0, 0.5, pan=-0.2)
C_LF += [(DUR, 3000)]; C_ARP += [(DUR, 400)]
KICKS.sort()
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for n, a, b in SECOES: print(f'  {int(tb(a) // 60)}:{tb(a) % 60:04.1f}  {n:8s} batidas {a}–{b}')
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
for a, b in SILS:
    i0, i1 = int(a * SR), int(b * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
VP = [(0, 0.4), (tb(24), 0.5), (tb(64), 0.65), (tb(92), 0.6), (tb(127), 0.85), (tb(132), 1.0), (tb(160) - 0.01, 1.0),
      (tb(160), 0.78), (tb(240), 0.8), (tb(240) + 0.01, 0.55), (tb(288), 0.62), (tb(320), 0.88), (tb(324), 1.0),
      (tb(392) - 0.01, 1.0), (tb(392), 0.62), (tb(427), 0.9), (tb(428), 1.0), (tb(K_VOZ), 1.0), (tb(K_FIM), 0.45), (DUR, 0.45)]
MUDO = CALA * np.interp(TT, *zip(*VP)).astype(np.float32)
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
def le(arq):
    x, _ = sf.read(str(DADOS / arq), dtype='float32'); y = np.zeros((NA, 2), dtype=np.float32)
    n = min(len(x), NA); y[:n] = x[:n]; return y

# --- a voz do Milton, 1:1 (a faixa É a gravação no tempo)
print('voz…', flush=True)
voz = le('vocals.wav')
h = int(0.05 * SR); en = np.array([np.mean(voz[i:i + h] ** 2) for i in range(0, NA, h)])
gate_v = np.repeat((10 * np.log10(en + 1e-12) > -52).astype(np.float32), h)[:NA]   # tira o vazamento nos instrumentais
gate_v = np.convolve(gate_v, np.ones(int(0.12 * SR)) / int(0.12 * SR), 'same').astype(np.float32)
voz = S.pico(S.hp(voz * gate_v[:, None], 100), 3000, 3.0, 0.8)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1), 6).clip(1e-10))
ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz = (voz * np.minimum(2.0, (nv / ref) ** -0.4)[:, None]).astype(np.float32)
cont = np.sqrt(S.lp(np.mean(voz ** 2, 1).astype(np.float64), 6).clip(1e-10))[::441]
cont = np.clip(np.log10(cont / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(np.float32)
def duck(x, prof): return x * (1 - prof * DUCK_C)[:, None]
def sc(x, prof, solta=0.12): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
# a orquestra/violões da gravação (stem "other"): mais presente na intro e no breakdown, baixinha no resto
orq = le('other.wav')
VO = [(0, 1.0), (tb(24), 0.8), (tb(64), 0.55), (tb(132), 0.4), (tb(240), 0.4), (tb(241), 1.0), (tb(288), 0.8),
      (tb(324), 0.4), (tb(K_VOZ), 0.4), (tb(K_VOZ + 8), 0.0), (DUR, 0.0)]
orq = S.hp(orq, 150) * (np.interp(TT, *zip(*VO)).astype(np.float32) * CALA)[:, None]

mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, pista=True):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db))
    if pista: x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
voz = voz * np.float32(ganho_ref(voz, -12.0)); mix += voz
sala_voz = S.reverb(voz, seg=3.5, escuro=6500, pre=0.04) * np.float32(0.35); del voz
entra(orq, -20, 0.2, pista=False); del orq
entra(duck(sc(S.lp_var(S.hp(render('arp'), 200), curva(C_ARP), q=1.5), 0.45), 0.45), -22, 0.3)
entra(duck(sc(S.delay_pingpong(S.hp(render('pluck'), 200), 3 * PER, 0.35, corte=4500), 0.35), 0.4), -18, 0.35)
entra(duck(sc(render('pad'), 0.55), 0.45), -21, 0.5)
entra(duck(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], 0.45), -20, 0.35)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.4), -24, 0.7)
entra(duck(S.hp(render('cordas'), 150), 0.4), -22, 0.6)
entra(duck(render('piano'), 0.3), -21, 0.5)
entra(duck(S.hp(render('stab'), 300), 0.4), -25, 0.3)
entra(duck(sc(S.lp_var(S.hp(render('leadf'), 200), curva(C_LF), q=1.3), 0.3), 0.4), -19, 0.4)
entra(duck(sc(S.delay_pingpong(S.hp(render('lead'), 250), 3 * PER, 0.28, corte=5000), 0.4), 0.35), -16.5, 0.35)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.08), -18)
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
x = render('fim'); entra(x, -20, 0.5, pista=False); del x
print('sala…', flush=True)
entra(S.reverb(envio, seg=3.5, escuro=7000, pre=0.03) * CALA[:, None], -19, pista=False); del envio
mix += sala_voz.astype(np.float32); del sala_voz
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:8s} {db(tb(a) + 0.02, tb(b) - 0.02):6.1f} dB')
