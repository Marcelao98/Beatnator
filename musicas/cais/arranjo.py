"""Cais (Milton Nascimento / Ronaldo Bastos, Clube da Esquina, 1972) como TRIP-HOP, com a voz do Milton da gravação
original — a faixa inteira segue a gravação 1:1 (dados/batidas.json, batidas.py): o Milton canta a ~98,5 bpm, que já é
andamento de trip-hop, então nada é esticado. A gravação não tem baixo nem quase bateria (voz, violão, piano): a pista
entra com o que falta — batida quebrada lenta com suingue, sub grave, piano elétrico, cordas, chiado de vinil.
Compasso 2/4 (bumbo no 1, caixa no 2); harmonia = as cifras da partitura do Retronator (dados/partitura.txt), que
batem compasso a compasso com a grade (conferido contra a análise alinhada; o croma da gravação saiu sujo demais).
Forma (R = batida da gravação; R 0 = 0,54 s):
  intro (16 batidas só de pista: o ostinato no piano elétrico, vinil, sub) → R 0 estrofe 1 (A Cm, 18 → Db/C, 12 → B, 24)
  → R 54 pausa: a batida some por 2 compassos e volta → R 66 estrofe 2 (B) → R 90 Cm → R 102 estrofe 3 (A → Db/C → B):
  cordas entrando, chimbal dobrando → R 156 a pista CALA: a última frase do Milton e o piano da gravação, sozinhos
  → R 188 a batida volta mais pesada, o tema do piano dobrado num pad, a voz com eco → R 236 a batida sai e o piano
  da gravação fecha sozinho.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, re, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
SR = S.SR; RNG = np.random.default_rng(1972); F32 = np.float32
AFIN = 0.07                                                          # a fita: ~+7 cents (estimate_tuning no stem "other")
_mtof = S.mtof
S.mtof = lambda m: _mtof(np.asarray(m, dtype=float) + AFIN)
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- partitura: melodias (ostinato e o tema do piano)
NOMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def ler(trecho, campo='outros'):
    """os compassos de um campo do trecho → [(t, dur, [midi])] em batidas, com as ligaduras juntadas"""
    comp = []; dentro = False
    for l in open(DADOS / 'partitura.txt'):
        l = l.strip()
        if l.startswith('trecho:'): dentro = l.split(':', 1)[1].strip() == trecho
        elif dentro and l.startswith(campo + ':'): comp += [c.strip() for c in l.split(':', 1)[1].split('|')]
    out = []; t = 0.0; lig = False
    for c in comp:
        for tok in c.split():
            nome, d = tok.rstrip('~').rsplit(':', 1); d = float(d)
            if nome != 'r':
                ms = []
                for n in nome.split('+'):
                    mm = re.match(r'([A-G])(b|#|n)?(-?\d)', n); ms.append(NOMES[mm[1]] + {'#': 1, 'b': -1}.get(mm[2], 0) + 12 * (int(mm[3]) + 1))
                if lig and out and out[-1][2] == ms: out[-1] = (out[-1][0], out[-1][1] + d, ms)
                else: out.append((t, d, ms))
            lig = tok.endswith('~'); t += d
    return out
OSTINATO = ler('A')                                                  # 9 compassos de 2/4 (18 batidas)
SOLO = ler('solo')                                                   # 20 compassos de 4/4 (80 batidas), escrito 8ª abaixo

# ---------------------------------------------------------------- harmonia por batida (as cifras da partitura)
AC = {'Cm79': (0, [0, 3, 7, 10, 2]), 'Cm69': (0, [0, 3, 7, 9, 2]), 'Db/C': (0, [1, 5, 8]), 'Fm/Eb': (3, [5, 8, 0]),
      'Eb7+/G': (7, [3, 7, 10, 2]), 'Absus/Bb': (10, [8, 1, 3]), 'Fsus/G': (7, [5, 10, 0]), 'Cm': (0, [0, 3, 7]),
      'Cm/Bb': (10, [0, 3, 7]), 'Cm/A': (9, [0, 3, 7]), 'Cm/Ab': (8, [0, 3, 7]), 'Ab/F': (5, [8, 0, 3]), 'Ab/Eb': (3, [8, 0, 3]),
      'Ab/D': (2, [8, 0, 3]), 'Ab/C': (0, [8, 0, 3]), 'Ab/Bb': (10, [8, 0, 3]), 'Bb79': (10, [10, 2, 5, 8, 0]),
      'Eb7+': (3, [3, 7, 10, 2]), 'Ab': (8, [8, 0, 3]), 'Ab/G': (7, [8, 0, 3])}
A_ = [('Cm79', 6), ('Cm69', 6), ('Cm79', 4), ('Cm69', 2)]; DB = [('Db/C', 12)]; CM = [('Cm79', 6), ('Cm69', 6)]
B_ = [('Fm/Eb', 6), ('Eb7+/G', 6), ('Absus/Bb', 4), ('Fsus/G', 2), ('Absus/Bb', 4), ('Fsus/G', 2)]
SOLO_AC = [('Cm', 4), ('Cm/Bb', 4), ('Cm/A', 4), ('Cm/Ab', 4), ('Ab/F', 4), ('Ab/Eb', 4), ('Ab/D', 4), ('Ab/C', 4), ('Ab/Bb', 8),
           ('Bb79', 8), ('Eb7+', 16), ('Ab', 4), ('Ab/G', 4), ('Ab/F', 4), ('Ab/Eb', 2), ('Ab/D', 2)]
HARM = [n for nome, d in A_ + DB + B_ + CM + B_ + CM + A_ + DB + B_ + SOLO_AC for n in [nome] * d]   # R 0–236
R_SOLO = 156; R_VOLTA = 188; R_FIM = 236; assert len(HARM) == R_FIM
def harm(r): return AC[HARM[min(max(0, r), R_FIM - 1)]]

# ---------------------------------------------------------------- tempo e forma
BAT = np.array(json.load(open(DADOS / 'batidas.json'))['lisa'])
N_INTRO = 16; PER0 = float(BAT[8] - BAT[0]) / 8; T0 = N_INTRO * PER0; OFF = T0 - BAT[0]   # a gravação entra em OFF
def tb(r):
    """batida R da gravação (negativa = intro) → segundos na faixa"""
    r = float(r)
    if r < 0: return T0 + r * PER0
    return OFF + (float(np.interp(r, np.arange(len(BAT)), BAT)) if r <= len(BAT) - 1 else float(BAT[-1] + (r - len(BAT) + 1) * (BAT[-1] - BAT[-2])))
SECOES = [('intro', -16, 0), ('est1a', 0, 18), ('est1b', 18, 54), ('pausa', 54, 66), ('est2', 66, 90), ('cm', 90, 102),
          ('est3a', 102, 132), ('est3b', 132, R_SOLO), ('piano', R_SOLO, R_VOLTA), ('volta', R_VOLTA, R_FIM), ('fim', R_FIM, 252)]
def secao(r): return next(((n, a, b) for n, a, b in SECOES if a <= r < b), ('fim', R_FIM, 252))
def K(nome, ponta=0): return next(a if ponta == 0 else b for n, a, b in SECOES if n == nome)
GRAV_DUR = sf.info(str(DADOS / 'gravacao.wav')).duration; DUR = OFF + GRAV_DUR + 1.0

# ---------------------------------------------------------------- instrumentos de fora do motor
def rhodes(m, dur, vel=1.0):
    """piano elétrico: FM de 2 operadores com o índice caindo (o 'sino' do ataque) + um parcial alto que some rápido"""
    f = float(S.mtof(m)); n = int((dur + 0.6) * SR); t = np.arange(n) / SR
    idx = (0.4 + 1.6 * vel) * np.exp(-t / 0.35) + 0.25
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) + 0.25 * vel * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t / 0.05)
    env = np.minimum(1, t / 0.004) * np.exp(-t / (1.8 * (261 / f) ** 0.4)) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.15))
    return np.tanh(0.9 * s * env) * vel
def sub(m, dur, vel=1.0):
    f = float(S.mtof(m)); n = int((dur + 0.12) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    env = np.minimum(1, t / 0.02) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.04))
    return np.tanh(1.4 * s * env) * vel
def caixa_seca(vel=1.0):
    """caixa de trip-hop: corpo grave curto + esteira abafada"""
    n = int(0.28 * SR); t = np.arange(n) / SR
    corpo = np.sin(2 * np.pi * (185 * t + 60 * (1 - np.exp(-t / 0.02)) * 0.02)) * np.exp(-t / 0.07)
    est = S.bp(RNG.standard_normal(n), 900, 5500) * np.exp(-t / 0.085)
    return np.tanh(1.5 * (0.7 * corpo + 0.9 * est)) * vel
def aro(vel=1.0):
    n = int(0.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1700 * t) + 0.5 * np.sin(2 * np.pi * 2650 * t)) * np.exp(-t / 0.012) * vel
def vinil(seg):
    """chiado e estalos de vinil (estéreo)"""
    n = int(seg * SR); x = np.zeros((n, 2), dtype=F32)
    for c in range(2):
        x[:, c] = S.bp(RNG.standard_normal(n), 1500, 7000) * 0.05
        for i in RNG.integers(0, n - 200, int(seg * 7)):
            k = int(RNG.integers(8, 60)); x[i:i + k, c] += (RNG.standard_normal(k) * np.exp(-np.arange(k) / (k / 4)) * RNG.uniform(0.2, 1.0)).astype(F32)
    return x

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []
def kick(t, v=1.0): ev('bumbo', t, S.bumbo, v); KICKS.append(t)
SUINGUE = 0.045                                                      # a semicolcheia ímpar atrasa (em batidas)
# batida por ciclo de 4 batidas (16 semicolcheias): bumbo, caixa (nas batidas 2 e 4), fantasmas
BATIDA = {'leve': dict(b={0: 0.8, 10: 0.6}, c={4: 0.55, 12: 0.6}, f={}),
          'cheia': dict(b={0: 1.0, 7: 0.5, 10: 0.85}, c={4: 0.85, 12: 0.9}, f={15: 0.3, 9: 0.2}),
          'pesada': dict(b={0: 1.0, 3: 0.6, 10: 0.95, 11: 0.55}, c={4: 1.0, 12: 1.0}, f={7: 0.3, 15: 0.4, 14: 0.25})}
TIPO = {'intro': None, 'est1a': 'leve', 'est1b': 'cheia', 'pausa': 'cheia', 'est2': 'cheia', 'cm': 'cheia', 'est3a': 'cheia',
        'est3b': 'pesada', 'piano': None, 'volta': 'pesada', 'fim': None}
for r in range(-N_INTRO, 252):
    nome, a, z = secao(r); i = r - a; fr = i / max(1, z - a - 1); t = tb(r); dt = tb(r + 1) - t
    baixo, cls = harm(r); tipo = TIPO[nome]
    if nome == 'pausa' and i < 4: tipo = None                         # a batida some por 2 compassos
    if nome == 'intro' and i >= 8: tipo = 'leve'
    def pos(s): return t + ((s % 4) / 4 + (SUINGUE if s % 2 else 0)) * dt
    # --- bateria
    if tipo:
        p = BATIDA[tipo]; c = i % 4
        for s in range(4 * c, 4 * c + 4):
            if s in p['b'] and not (nome == 'intro' and s != 0): kick(pos(s), p['b'][s] * (0.6 if nome == 'intro' else 1))
            if s in p['c'] and nome != 'intro':
                ev('caixa', pos(s), caixa_seca, p['c'][s])
                if tipo != 'leve': ev('palma', pos(s) + 0.008, S.palma, 0.6 * p['c'][s])
            if s in p['f']: ev('caixa', pos(s), caixa_seca, p['f'][s] * 0.6)
            if s % 2 == 0: ev('chimbal', pos(s), S.chimbal, False, (0.5 if s % 4 == 2 else 0.3) * (0.7 if tipo == 'leve' else 1), pan=0.25)
            elif tipo == 'pesada' or (nome == 'est3a' and fr > 0.5): ev('chimbal', pos(s), S.chimbal, False, 0.2, pan=0.25)
        if tipo != 'leve' and c == 3 and (i // 4) % 2 == 1: ev('aberto', pos(14), S.chimbal, True, 0.4, pan=-0.2)
        if tipo == 'leve' and c % 2 == 1: ev('aro', t, aro, 0.5, pan=-0.3)
    # --- sub grave: nota longa por acorde (reataca a cada compasso de 2/4)
    if i % 2 == 0 and nome not in ('piano', 'fim') and not (nome == 'intro' and i < 8):
        ev('sub', t, sub, em(baixo, 24 if baixo >= 5 else 36), (tb(r + 2) - t) * 0.97, 0.9)
        if tipo in ('cheia', 'pesada') and i % 4 == 2: ev('sub', pos(3) + dt, sub, em(baixo, 24 if baixo >= 5 else 36) + 12, dt * 0.2, 0.5)
    # --- piano elétrico: o acorde a cada compasso (some quando o piano de verdade fica sozinho)
    if i % 2 == 0 and nome not in ('piano', 'fim', 'intro'):
        vs = sorted(em(p, 55) for p in cls[:4])
        for q, m in enumerate(vs): ev('rhodes', t + 0.012 * q, rhodes, m, (tb(r + 2) - t) * 0.95, 0.55 - 0.04 * q, pan=(q - 1.5) * 0.25)
    # --- pad e cordas
    if i % 2 == 0 and nome != 'fim':
        d2 = tb(r + 2) - t
        if nome in ('intro', 'pausa', 'cm', 'piano') or tipo is None:
            for m in sorted(em(p, 60) for p in cls[:3]): ev('pad', t, S.nota_pad, m, d2, 0.6, 0.5, 1.5)
        if nome in ('est3a', 'est3b', 'volta') and r >= 120:
            for q, m in enumerate(sorted(em(p, 62) for p in cls[:3])): ev('cordas', t, S.nota_arco, m, d2 * 0.99, 0.7, pan=(q - 1) * 0.5)
            ev('cordas', t, S.nota_arco, em(baixo, 43), d2 * 0.99, 0.6)
# --- o ostinato no piano elétrico: na intro (sozinho) e de leve nas partes em Dó menor sem voz
for k0, n_bat, v in ((-16, 16, 0.9), (54, 12, 0.6), (90, 12, 0.6)):
    for t_, d, ms in OSTINATO:
        if t_ < n_bat:
            for m in ms: ev('ost', tb(k0 + t_), rhodes, m, d * PER0 * 1.5, v, pan=0.2 if (t_ * 2) % 2 else -0.2)
# --- a volta: o tema do piano (compassos 9–20 do solo) dobrado num pad brilhante, 8ª acima do escrito
for t_, d, ms in SOLO:
    if t_ >= R_VOLTA - R_SOLO - 0.01:
        ta = tb(R_SOLO + t_); du = tb(R_SOLO + t_ + d) - ta
        for m in ms: ev('tema', ta, S.nota_pad, m + 12, du * 0.95, 0.8, 0.05, 0.4)
# --- efeitos
ev('fx', tb(R_SOLO - 8), S.subida, tb(R_SOLO) - tb(R_SOLO - 8), 0.5); ev('fx', tb(R_VOLTA - 8), S.subida, tb(R_VOLTA) - tb(R_VOLTA - 8), 0.8)
ev('fx', tb(58 - 4), S.subida, tb(58) - tb(54), 0.35)
for r, v in ((0, 0.4), (18, 0.5), (58, 0.5), (102, 0.5), (132, 0.7), (R_VOLTA, 1.0)): ev('fx', tb(r), S.impacto, v); ev('pratos', tb(r), S.prato, v * 0.7)
ev('pratos', tb(R_FIM), S.prato, 0.6); kick(tb(R_FIM), 0.9)
KICKS.sort()
def mmss(t): return f'{int(t // 60)}:{t % 60:04.1f}'
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); a gravação entra em {OFF:.2f} s', flush=True)
for n, a, b in SECOES: print(f'  {mmss(tb(a))}  {n:6s} R {a}–{b}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- render
NA = int(DUR * SR) + SR; TT = np.arange(NA) / SR
def rampa(niveis, padrao=(1, 1)):
    p = [(0, niveis.get(SECOES[0][0], padrao)[0])]
    for n, a, b in SECOES: p += [(tb(a) + 0.01, niveis.get(n, padrao)[0]), (tb(b) - 0.01, niveis.get(n, padrao)[1])]
    p.append((DUR, p[-1][1])); return np.interp(TT, *zip(*p)).astype(F32)
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(F32)
MUDO = rampa({'intro': (0.6, 0.75), 'est1a': (0.7, 0.75), 'est1b': (0.85, 0.85), 'pausa': (0.8, 0.85), 'est2': (0.88, 0.9),
              'cm': (0.9, 0.9), 'est3a': (0.9, 0.95), 'est3b': (0.95, 1.0), 'piano': (0.5, 0.6), 'volta': (1, 1), 'fim': (0.6, 0.0)})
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
def le(*arqs):
    y = np.zeros((NA, 2), dtype=F32); i = int(OFF * SR)
    for arq in arqs:
        x, _ = sf.read(str(DADOS / arq), dtype='float32'); n = min(len(x), NA - i); y[i:i + n] += x[:n]
    return y
def sc(x, prof, solta=0.16): return S.sidechain(x, KICKS, prof, solta).astype(F32)

print('voz…', flush=True)
voz = le('vocals.wav')
h = int(0.05 * SR); en = np.array([np.mean(voz[i:i + h] ** 2) for i in range(0, NA, h)])
gate_v = np.repeat((10 * np.log10(en + 1e-12) > -55).astype(F32), h)[:NA]            # tira o vazamento do piano no final
gate_v = np.convolve(gate_v, np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same').astype(F32)
voz = S.pico(S.hp(voz * gate_v[:, None], 90), 3000, 2.5, 0.8).astype(F32)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1).astype(np.float64), 6).clip(1e-10))
ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz = (voz * np.minimum(2.0, (nv / ref) ** -0.4)[:, None]).astype(F32)
cont = np.clip(np.log10(nv[::441] / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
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
voz = voz * F32(ganho_ref(voz, -12.5)); mix += voz
sala_voz = (S.reverb(voz, seg=3.0, escuro=6000, pre=0.05) * 0.3).astype(F32)
eco = voz * rampa({'volta': (1, 1), 'piano': (0.5, 0.8)}, (0, 0))[:, None]              # a voz com eco na volta
sala_voz += (S.delay_pingpong(eco, 1.5 * PER0, 0.5, corte=3000) * 0.45).astype(F32); del voz, eco
banda = le('other.wav', 'drums.wav', 'bass.wav')                                      # o violão e o piano do disco, inteiros
banda *= rampa({'intro': (0, 0), 'est1a': (0.85, 0.85), 'piano': (1.15, 1.15), 'volta': (0.95, 0.95), 'fim': (1.1, 1.1)}, (0.8, 0.8))[:, None]
entra(banda, -16.5, 0.12, pista=False); del banda
x = vinil(DUR); entra(np.pad(x, ((0, NA - len(x)), (0, 0))), -40, pista=False); del x
entra(duck(S.lp(render('rhodes'), 2600), 0.35), -22, 0.35)
entra(S.lp_var(render('ost'), curva([(0, 500), (tb(0), 3500), (DUR, 3500)]), q=1.1), -19, 0.5)
entra(duck(sc(S.lp(render('pad'), 2200), 0.3), 0.4), -23, 0.6)
entra(duck(sc(S.lp(S.hp(render('cordas'), 180), 5000), 0.2), 0.3) * rampa({'est3a': (0.3, 0.8), 'est3b': (0.8, 1.0), 'volta': (1, 1)}, (0, 0))[:, None], -20, 0.6)
entra(duck(S.lp(S.hp(render('tema'), 300), 4500), 0.3), -18, 0.55)
entra(sc(S.lp(render('sub'), 220), 0.5, 0.12), -15.5)
entra(S.lp(render('bumbo'), 3500), -14.5)
entra(render('caixa'), -17.5, 0.35)
entra(render('palma'), -25, 0.3)
entra(render('aro'), -27, 0.4)
entra(S.lp(render('chimbal'), 9000), -30, 0.1)
entra(render('aberto'), -29, 0.15)
entra(render('pratos'), -27, 0.3)
entra(S.lp(render('fx'), 6000), -25, 0.3)
print('sala…', flush=True)
entra(S.reverb(envio, seg=3.2, escuro=5500, pre=0.03), -20, pista=False); del envio
mix += sala_voz; del sala_voz
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s; pico {np.abs(mix).max():.2f}')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:6s} {db(tb(a) + 0.02, min(DUR, tb(b)) - 0.02):6.1f} dB')
