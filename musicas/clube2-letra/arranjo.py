"""Clube da Esquina nº 2 COM A LETRA (Milton Nascimento / Lô Borges, letra de Márcio Borges), na voz do Flávio Venturini
(canal oficial dele, youtube RteUq24s1gA), como VOCAL TRANCE. Irmã da versão do vocalise do Milton (../clube2/).
A gravação é a espinha: a voz 1:1 e a pista na grade dela (141 colcheias por minuto, 4/4 lento a ♩ ≈ 70; um compasso
da gravação = 8 batidas = 2 compassos da pista), em Dó maior (um tom abaixo do Milton), afinação 440.
A ideia dele: "Porque se chamava homem, também se chamava sonhos…" → os "sonhos" picotados, repetidos, dobrados e
subindo → silêncio → o DROP no "NÃO ENVELHECEM". Isso é uma INSERÇÃO: depois do 1º "sonhos" (batida 145 da gravação)
entram 16 batidas novas de "sonhos" picotados (o 2º "sonhos" da gravação, com o tom subindo pela escala); o "e sonhos"
original sai, e o "não envelhecem" é colado com o "não" exatamente no 1º tempo do drop; dali em diante a gravação
segue 1:1, 16 batidas atrasada. As repetições que a música já tem viram os outros builds: "rio, rio, rio" → DROP 2
(no instrumental, o refrão no lead) e "gente, gente, gente…" → DROP 3 (os refrões "E lá se vai mais um dia" por cima).
Palavras e tempos: faster-whisper (word timestamps) + pyin/energia, conferidos sílaba a sílaba.
Forma (R = batida da gravação): 0 intro → 64 "Porque se chamava moço" (a pista escalando) → 112 subida → 145 os
SONHOS (inserção) → 148 DROP 1 "não envelhecem" → 192 groove (o refrão filtrado) → 224 "E lá se vai mais um dia" →
256 verso 2 (breakdown: piano, cordas) → 288 subida → "rio, rio, rio" → 316 DROP 2 → 384 verso 3 → "gente, gente…"
→ 444 DROP 3 (os refrões) → 576 a bateria da gravação para: o último "mais um dia" com a banda, e o fim.
Uso: python arranjo.py <saida.wav>"""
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

# ---------------------------------------------------------------- tempo: a gravação + a inserção dos "sonhos"
BAT = np.array(json.load(open(DADOS / 'batidas.json'))['lisa'])
PER = float(np.median(np.diff(BAT[-40:])))
def tb(r):
    r = float(r)
    return float(np.interp(r, np.arange(len(BAT)), BAT)) if r <= len(BAT) - 1 else float(BAT[-1] + (r - len(BAT) + 1) * PER)
R_INS = 148; N_INS = 16; P_INS = tb(R_INS + 1) - tb(R_INS); T_INS = N_INS * P_INS
def tp(r): return tb(r) + (T_INS if r >= R_INS else 0.0)            # batida da gravação → segundos na faixa
def ti(i): return tb(R_INS) + i * P_INS                              # batida i da inserção → segundos
T_DROP1 = tp(R_INS)
R_BAT_FIM = len(BAT) - 1                                             # a bateria da gravação para aqui (~248 s)
GRAV_DUR = sf.info(str(DADOS / 'gravacao.wav')).duration
DUR = GRAV_DUR + T_INS + 4.0
SECOES = [('intro', 0, 64), ('verso1', 64, 112), ('sobe1', 112, 148), ('drop1', 148, 192), ('groove', 192, 224),
          ('refrao1', 224, 256), ('verso2', 256, 288), ('sobe2', 288, 315), ('sil2', 315, 316), ('drop2', 316, 384),
          ('verso3', 384, 428), ('sobe3', 428, 443), ('sil3', 443, 444), ('drop3', 444, R_BAT_FIM),
          ('final', R_BAT_FIM, R_BAT_FIM + 40)]
def secao(r):
    for nome, a, b in SECOES:
        if a <= r < b: return nome, (r - a) / max(1, b - a - 1)
    return 'fim', 1.0
def harm(r):
    bl = HARM['blocos']; return bl[min(int(r) // 4, len(bl) - 1)]['baixo'], bl[min(int(r) // 4, len(bl) - 1)]['classes']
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
KICKS = []; GATE_JAN = []
C_ARP = [(0, 300)]; C_LF = [(0, 500)]
def kick(t, v=1.0, faixa='bumbo'): ev(faixa, t, S.bumbo, v); KICKS.append(t)
def rufo(t0, t1, v=1.0, n=48):
    for i in range(n):
        fr = i / n; ev('caixa', t0 + (t1 - t0) * fr ** 0.8, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.9 * v)
def melodia(faixa, r0, linha, fn, transp=0, vel=1.0, curta=None, ate=None, **kw):
    for t, d, m in linha:
        if ate is not None and r0 + t >= ate: break
        ta = tp(r0 + t); du = tp(r0 + t + d) - ta
        ev(faixa, ta, fn, *((m + transp, du * 0.92, vel) if curta is None else (m + transp, vel, curta)), **kw)
DROPS = ('drop1', 'drop2', 'drop3')
def batida(t, dt, r, nome, fr, baixo, cls, j):
    """uma batida da pista (t, duração dt), na seção nome"""
    drop = nome in DROPS
    if nome == 'intro':
        if r % 2 == 0 or r >= 32: kick(t, 0.3 + 0.3 * r / 64, 'bumbof')
    elif nome in ('verso1', 'verso2', 'verso3'):
        if nome == 'verso2': kick(t, 0.35, 'bumbof') if r >= 272 else None
        else:
            kick(t, 0.8 if nome == 'verso1' else 0.85)
            ev('aberto', t + dt / 2, S.chimbal, True, 0.35, pan=-0.15)
            if nome == 'verso3' and j % 2: ev('palma', t, S.palma, 0.7)
    elif nome.startswith('sobe'):
        kick(t, 0.7 + 0.3 * fr)
        ev('aberto', t + dt / 2, S.chimbal, True, 0.3 + 0.3 * fr, pan=-0.15)
        if fr > 0.6: kick(t + dt / 2, 0.5 + 0.4 * fr)
        if fr > 0.3:
            for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.25 + 0.2 * fr, pan=0.25)
    elif nome == 'final':
        pass
    else:
        kick(t, 1.0 if drop else 0.85)
        ev('aberto', t + dt / 2, S.chimbal, True, 0.6 if drop else 0.42, pan=-0.15)
        if j % 2: ev('palma', t, S.palma, 1.0 if drop else 0.75)
        if drop or nome == 'refrao1':
            for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
        if nome in ('drop2', 'drop3'): ev('ride', t, ride, 0.5 + (0.2 if j == 0 else 0), pan=0.35)
    rola = drop or nome in ('verso1', 'groove', 'refrao1', 'verso3') or (nome.startswith('sobe') and fr >= 0.2)
    if rola:
        for q in (1, 2, 3): ev('baixo', t + q * dt / 4, S.nota_baixo, em(baixo, 33), dt / 4 * 0.8, 0.9)
    if nome not in ('verso2', 'final') or (nome == 'verso2' and r >= 272):
        seq = sorted(em(p, 60) for p in cls[:3]); seq = seq + [seq[0] + 12]
        for q in range(4):
            ev('arp', t + q * dt / 4, S.nota_pluck, seq[(j * 4 + q) % len(seq)], 0.5, 0.12, pan=0.35 * (1 if q % 2 else -1))
def harmonia_bloco(t, d4, r, nome, baixo, cls):
    drop = nome in DROPS; vs = sorted(em(p, 55) for p in cls[:3])
    if drop:
        for m in vs + [vs[-1] + 12]: ev('gate', t, S.nota_pad, m, d4 * 0.99, 0.85, 0.01, 0.15)
        GATE_JAN.append((t, t + d4))
        if nome != 'drop1':
            for i_, m in enumerate(sorted(em(p, 62) for p in cls[:3])): ev('coro', t, S.nota_coro, m, d4 * 0.95, 0.45, pan=(i_ - 1) * 0.5)
        if r % 8 == 4: ev('stab', t, S.nota_pluck, em(cls[0], 67), 0.4, 0.08)
    else:
        ev('pad', t, S.nota_pad, em(baixo, 43), d4, 0.6, 0.5, 1.4)
        for m in vs: ev('pad', t, S.nota_pad, m, d4, 0.7, 0.6 if nome in ('intro', 'verso2', 'final') else 0.35, 1.5)
    if nome == 'verso2':
        for i_, m in enumerate(sorted(em(p, 48) for p in cls[:3])): ev('cordas', t, S.nota_arco, m + 12, d4 * 0.98, 0.7, pan=(i_ - 1) * 0.6)
        dt = d4 / 4
        for q, m in enumerate(vs + [em(cls[0], 67)]): ev('piano', t + q * dt, piano, m, d4 - q * dt, 0.5 - 0.05 * q, pan=-0.2)
        ev('piano', t, piano, em(baixo, 36), d4, 0.6, pan=-0.2)

for r in range(0, R_BAT_FIM + 40):
    nome, fr = secao(r)
    if nome.startswith('sil'): continue
    t = tp(r); dt = tb(r + 1) - tb(r); baixo, cls = harm(r); j = r % 4      # (durações sem a inserção)
    if r < R_BAT_FIM: batida(t, dt, r, nome, fr, baixo, cls, j)
    if r % 4 == 0 and r < R_BAT_FIM: harmonia_bloco(t, tb(r + 4) - tb(r), r, nome, baixo, cls)
# o fim: a bateria da gravação para; um Dó com sétima maior por baixo do último "mais um dia"
for m in (36, 48, 55, 59, 64, 67, 71): ev('fim', tp(R_BAT_FIM), S.nota_pad, m, GRAV_DUR + T_INS - tp(R_BAT_FIM), 0.55, 2.0, 4.0)

# --- a INSERÇÃO: os "sonhos" picotados (16 batidas), sobre o acorde do c. 144 sustentado, a pista subindo
b_ins, c_ins = harm(144)
for i in range(N_INS):
    t = ti(i); fr = i / (N_INS - 1)
    if i < 15:
        k_ = 1 if i < 8 else 2 if i < 12 else 4
        for q in range(k_): kick(t + q * P_INS / k_, 0.75 + 0.25 * fr)
        ev('aberto', t + P_INS / 2, S.chimbal, True, 0.5, pan=-0.15)
        for q in (1, 2, 3): ev('baixo', t + q * P_INS / 4, S.nota_baixo, em(b_ins, 33), P_INS / 4 * 0.8, 0.9)
    if i % 4 == 0 and i < 15:
        vs = sorted(em(p, 55) for p in c_ins[:3])
        for m in vs: ev('pad', t, S.nota_pad, m, 4 * P_INS * (0.75 if i == 12 else 1.0), 0.75, 0.2, 0.3)
rufo(ti(8), ti(15), 1.0, 56); ev('fx', tb(112), S.subida, ti(15) - tb(112), 1.0)
SILS = [(ti(15), ti(16)), (tp(315), tp(316)), (tp(443), tp(444))]

# --- melodias: o refrão nos trechos sem voz
melodia('leadf', 192, REFRAO, S.nota_lead, -12, 0.7)                               # groove: o refrão filtrado
for o, v in ((0, 1.0), (-12, 0.5)): melodia('lead', 320, REFRAO, S.nota_lead, o, v, ate=351)   # drop 2
for o, v in ((0, 1.0), (-12, 0.5), (12, 0.35)): melodia('lead', 536, REFRAO, S.nota_lead, o, v, ate=574)   # drop 3
melodia('pluck', 264, REFRAO, S.nota_pluck, -12, 0.7, 0.25, pan=0.1)                # verso 2: o refrão no pluck

# --- efeitos e automação
ev('fx', 0.0, S.subida, tb(64), 0.3)
C_ARP += [(tb(64), 400), (tb(112), 900), (ti(15), 8000), (T_DROP1, 5000), (tp(192), 5500), (tp(193), 2000),
          (tp(256), 1500), (tp(272), 500), (tp(288), 900), (tp(315), 8000), (tp(316), 5000), (tp(384), 6000), (tp(385), 1500),
          (tp(443), 8000), (tp(444), 5000), (tp(R_BAT_FIM), 6000), (tp(R_BAT_FIM + 8), 400)]
C_LF += [(tp(192), 500), (tp(224), 5000)]
rufo(tp(300), tp(315), 1.0); ev('fx', tp(288), S.subida, tp(315) - tp(288), 0.8)
rufo(tp(428), tp(443), 1.0, 64); ev('fx', tp(420), S.subida, tp(443) - tp(420), 1.0)
for t0, v in ((T_DROP1, 1.0), (tp(316), 1.0), (tp(444), 1.0), (tp(256), 0.6), (tp(64), 0.5)):
    ev('fx', t0, S.impacto, v); ev('pratos', t0, S.prato, v)
for r0 in (224, 352, 480, 512): ev('pratos', tp(r0), S.prato, 0.7)
C_LF += [(DUR, 3000)]; C_ARP += [(DUR, 400)]
KICKS.sort()
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); inserção {T_INS:.2f} s', flush=True)
for n, a, b in SECOES: print(f'  {int(tp(a) // 60)}:{tp(a) % 60:04.1f}  {n:8s} R {a}–{b}')
print(f'  sonhos {int(ti(0) // 60)}:{ti(0) % 60:04.1f}   DROP 1 ("não") {int(T_DROP1 // 60)}:{T_DROP1 % 60:04.1f}')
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
VP = [(0, 0.4), (tb(64), 0.5), (tb(112), 0.55), (ti(14), 0.78), (T_DROP1, 1.0), (tp(192) - 0.01, 1.0), (tp(192), 0.72),
      (tp(224), 0.8), (tp(256) - 0.01, 0.8), (tp(256), 0.55), (tp(288), 0.6), (tp(315), 0.9), (tp(316), 1.0),
      (tp(384) - 0.01, 1.0), (tp(384), 0.7), (tp(428), 0.72), (tp(443), 0.92), (tp(444), 1.0), (tp(R_BAT_FIM), 1.0),
      (tp(R_BAT_FIM + 8), 0.5), (DUR, 0.5)]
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
def rampa(y, ms=10):
    nf = int(ms / 1000 * SR); nf = min(nf, len(y) // 2); y = y.copy()
    y[:nf] *= np.linspace(0, 1, nf)[:, None]; y[-nf:] *= np.linspace(1, 0, nf)[:, None]; return y
def cola(dst, y, t0, g=1.0):
    i = int(round(t0 * SR)); k = min(len(y), NA - i)
    if k > 0: dst[i:i + k] += y[:k] * np.float32(g)
def com_insercao(x):
    """o stem da gravação na linha do tempo da faixa: até R_INS 1:1, depois atrasado de T_INS"""
    y = np.zeros((NA, 2), dtype=np.float32); i0 = int(tb(R_INS) * SR)
    y[:i0] = x[:i0]; resto = x[i0:]; k = min(len(resto), NA - i0 - int(T_INS * SR))
    y[i0 + int(T_INS * SR):i0 + int(T_INS * SR) + k] = resto[:k]; return y
def tom(y, semitons):
    """muda a altura sem mudar a duração (rubberband via ffmpeg, formante preservado)"""
    if semitons == 0: return y
    with tempfile.TemporaryDirectory() as d:
        sf.write(f'{d}/a.wav', y, SR)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{d}/a.wav', '-af',
                        f'rubberband=pitch={2 ** (semitons / 12):.6f}:formant=preserved:transients=crisp', f'{d}/b.wav'], check=True)
        z, _ = sf.read(f'{d}/b.wav', dtype='float32')
    return z[:len(y)] if len(z) >= len(y) else np.concatenate([z, np.zeros((len(y) - len(z), 2), np.float32)])

# --- a voz do Flávio
print('voz…', flush=True)
vg, _ = sf.read(str(DADOS / 'vocals.wav'), dtype='float32')
def trecho(r0, r1): return vg[int(tb(r0) * SR):int(tb(r1) * SR)].copy()
voz = np.zeros((NA, 2), dtype=np.float32)
cola(voz, rampa(vg[:int(tb(146.0) * SR)]), 0.0)                       # 1:1 até o 1º "sonhos"
SONHO1 = rampa(trecho(143.1, 145.5), 15)                               # "sonhos" (sol–lá)
SONHO2 = rampa(trecho(147.35, 149.0), 15)                              # "sonhos" (fá–mi), o 2º
NAO = rampa(trecho(149.05, 154.8), 8)                                  # "não envelhecem"
# os picotes: (batida da inserção, qual, semitons, duração em batidas) — subindo pela escala, mais rápido
PICOTES = [(0, SONHO1, 0, 2), (2, SONHO2, 0, 2), (4, SONHO1, 0, 2), (6, SONHO2, 0, 2),
           (8, SONHO2, 2, 1), (9, SONHO2, 2, 1), (10, SONHO2, 4, 1), (11, SONHO2, 4, 1),
           (12, SONHO2, 5, .5), (12.5, SONHO2, 5, .5), (13, SONHO2, 7, .5), (13.5, SONHO2, 7, .5),
           (14, SONHO2, 9, .25), (14.25, SONHO2, 9, .25), (14.5, SONHO2, 12, .25), (14.75, SONHO2, 12, .25)]
cache = {}
for i, clip, st, d in PICOTES:
    chave = (id(clip), st)
    if chave not in cache: cache[chave] = tom(clip, st)
    y = cache[chave][:int(d * P_INS * SR * 0.95)]; y = rampa(y, 6)
    cola(voz, y, ti(i), 0.7)
    if i >= 8:                                                         # dobrado: a 8ª de baixo (e a de cima no fim)
        cola(voz, rampa(tom(y, -12), 6), ti(i), 0.3)
        if i >= 12: cola(voz, rampa(tom(y, 12), 6), ti(i), 0.18)
cola(voz, NAO, T_DROP1 - (tb(149.25) - tb(149.05)))                    # o "NÃO" no 1º tempo do drop
cola(voz, rampa(vg[int(tb(155.5) * SR):]), tp(155.5))                  # e a gravação segue, 16 batidas atrasada
del vg
voz = S.pico(S.hp(voz, 100), 3000, 3.0, 0.8)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1), 6).clip(1e-10))
ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz = (voz * np.minimum(2.0, (nv / ref) ** -0.4)[:, None]).astype(np.float32)
cont = np.sqrt(S.lp(np.mean(voz ** 2, 1).astype(np.float64), 6).clip(1e-10))[::441]
cont = np.clip(np.log10(cont / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(np.float32)
def duck(x, prof): return x * (1 - prof * DUCK_C)[:, None]
def sc(x, prof, solta=0.12): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
# a banda (stem "other": violões, teclados, cordas): presente na intro, no verso 2 e no final; baixinha no resto;
# muda na inserção (o acorde fica com os pads)
x, _ = sf.read(str(DADOS / 'other.wav'), dtype='float32'); banda = com_insercao(x); del x
VO = [(0, 1.0), (tb(64), 0.7), (tb(112), 0.5), (ti(0), 0.4), (ti(1), 0.0), (T_DROP1, 0.0), (T_DROP1 + 0.01, 0.35),
      (tp(256), 0.35), (tp(257), 0.9), (tp(288), 0.6), (tp(316), 0.35), (tp(R_BAT_FIM), 0.35), (tp(R_BAT_FIM + 4), 1.0), (DUR, 1.0)]
banda = S.hp(banda, 150) * (np.interp(TT, *zip(*VO)).astype(np.float32) * CALA)[:, None]
# no final a bateria da gravação parou: o baixo da gravação volta junto com a banda
x, _ = sf.read(str(DADOS / 'bass.wav'), dtype='float32'); bx = com_insercao(x); del x
bx *= (TT >= tp(R_BAT_FIM)).astype(np.float32)[:, None]

mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, pista=True):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db))
    if pista: x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
voz = voz * np.float32(ganho_ref(voz, -12.0)); mix += voz
sala_voz = S.reverb(voz, seg=3.0, escuro=6500, pre=0.04) * np.float32(0.3); del voz
entra(banda, -20, 0.15, pista=False); del banda
entra(bx, -22, 0.0, pista=False); del bx
entra(duck(sc(S.lp_var(S.hp(render('arp'), 200), curva(C_ARP), q=1.5), 0.45), 0.45), -22, 0.3)
entra(duck(sc(S.delay_pingpong(S.hp(render('pluck'), 200), 3 * PER, 0.35, corte=4500), 0.35), 0.4), -19, 0.35)
entra(duck(sc(render('pad'), 0.55), 0.45), -21, 0.5)
entra(duck(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], 0.45), -20, 0.35)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.4), -24, 0.7)
entra(duck(S.hp(render('cordas'), 150), 0.4), -22, 0.6)
entra(duck(render('piano'), 0.3), -21, 0.5)
entra(duck(S.hp(render('stab'), 300), 0.4), -25, 0.3)
entra(duck(sc(S.lp_var(S.hp(render('leadf'), 200), curva(C_LF), q=1.3), 0.3), 0.4), -19, 0.4)
entra(duck(sc(S.delay_pingpong(S.hp(render('lead'), 250), 3 * PER, 0.28, corte=5000), 0.4), 0.3), -16.5, 0.35)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.08), -18)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 300), -18)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(render('ride'), -28, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -24, 0.2)
entra(S.lp(render('fx'), 9000), -23, 0.2)
x = render('fim'); entra(x, -22, 0.5, pista=False); del x
print('sala…', flush=True)
entra(S.reverb(envio, seg=3.5, escuro=7000, pre=0.03) * CALA[:, None], -19, pista=False); del envio
CALA1 = np.ones(NA, dtype=np.float32); i0, i1 = int(ti(15) * SR), int(ti(16) * SR); CALA1[i0:i0 + 300] = np.linspace(1, 0, 300); CALA1[i0 + 300:i1] = 0
mix += (sala_voz * CALA1[:, None]).astype(np.float32); del sala_voz      # o silêncio antes do "NÃO" é silêncio mesmo
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:8s} {db(tp(a) + 0.02, tp(b) - 0.02):6.1f} dB')
print(f'  sonhos   {db(ti(0), ti(15)):6.1f} dB   silêncio {db(ti(15) + 0.03, ti(16) - 0.02):6.1f} dB')
