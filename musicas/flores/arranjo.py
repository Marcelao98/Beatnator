"""PRA NÃO DIZER QUE NÃO FALEI DAS FLORES (Geraldo Vandré, 1968) — hino pesado, com a voz e o violão da gravação.
A gravação toca inteira, 1:1 (nada é esticado, cortado nem afinado); a pista segue a grade dela (dados/batidas.json).
É uma guarânia: compasso de 3, ~111 → 117 bpm, só dois acordes (Fá menor e Mi♭, meio semitom acima do diapasão).
O truque: um compasso de 3 dura o mesmo que 4 bumbos a ~150 bpm (hardstyle). Nas estrofes a pista MARCHA em 6/8
(2 bumbos por compasso, caixa de parada militar) e deixa a letra na frente; nos refrões cai o DROP, 4 bumbos por
compasso por cima do 3 dele (dois contra três), e a multidão cresce a cada refrão: cópias da voz com atrasos de
milésimos (sem mexer na altura) + coro e lead sintetizados cantando a melodia medida da voz (dados/melodia.json).
Linha do tempo (compassos de 3; c. n começa na batida R = 2 + 3n):
  c.   0 violão sozinho          c.   8 estrofe 1 (só um grave)      c.  24 violão: o bumbo de marcha chega
  c.  32 estrofe 2: a marcha     c.  48 REFRÃO 1: o primeiro coro    c.  64 violão: subida
  c.  72 estrofe 3: marcha pesada c. 88 REFRÃO 2 = DROP 1            c. 104 violão: respiro
  c. 112 estrofe 4: pesada + arpejo c. 128 REFRÃO 3 = DROP 2 (lead)  c. 144 violão: quase silêncio
  c. 152 estrofes 5 e 6: a subida de 50 s   c. 184 REFRÃO FINAL = DROP 3 e (c. 200) DROP 4
  c. 212 o golpe final; a gravação some sozinha (o fade é dela), voz e violão.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI / 'dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
SR = S.SR; RNG = np.random.default_rng(1968); F32 = np.float32
H = json.load(open(DADOS / 'harmonia.json')); AFIN = H['afinacao']; FASE = H['fase']
_mtof = S.mtof
S.mtof = lambda m: _mtof(np.asarray(m, dtype=float) + AFIN)        # os sintes na afinação da gravação
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- a grade, a harmonia, a melodia
BAT = np.array(json.load(open(DADOS / 'batidas.json'))['lisa']); PER = float(np.median(np.diff(BAT[-40:])))
def tb(r):
    r = float(r); return float(np.interp(r, np.arange(len(BAT)), BAT)) if r <= len(BAT) - 1 else float(BAT[-1] + (r - len(BAT) + 1) * PER)
def tp(c, x=0.0): return tb(FASE + 3 * c + x)                       # compasso c, x batidas dentro dele → segundos
AC = H['dois']['acordes']; MEIOS = H['dois']['meios']
def ch(c, x=0.0): return AC[MEIOS[min(2 * c + int(x >= 1.5), len(MEIOS) - 1)]]   # classes do acorde (a 1ª é a raiz)
MEL = json.load(open(DADOS / 'melodia.json'))
SECOES = [('violao0', 0, 8), ('estrofe1', 8, 24), ('violao1', 24, 32), ('estrofe2', 32, 48), ('refrao1', 48, 64),
          ('violao2', 64, 72), ('estrofe3', 72, 88), ('drop1', 88, 104), ('violao3', 104, 112), ('estrofe4', 112, 128),
          ('drop2', 128, 144), ('violao4', 144, 152), ('subida', 152, 184), ('drop3', 184, 200), ('drop4', 200, 212),
          ('fim', 212, 218)]
def C(nome, ponta=0): return next(a if ponta == 0 else b for n, a, b in SECOES if n == nome)
def T(nome, ponta=0): return tp(C(nome, ponta))
DUR = 354.0; DROPS = ('drop1', 'drop2', 'drop3', 'drop4')
SILS = [(tp(87, 1.5), tp(88)), (tp(127, 1.5), tp(128)), (tp(183, 1.5), tp(184)), (tp(199, 2.25), tp(200))]   # só a pista cala
def mmss(t): return f'{int(t // 60)}:{t % 60:04.1f}'

# ---------------------------------------------------------------- instrumentos de fora do motor
def sub(m, dur, vel=1.0):
    f = float(S.mtof(m)); n = int((dur + 0.12) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    return np.tanh(1.4 * s * np.minimum(1, t / 0.02) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.04))) * vel
def caixa_parada(vel=1.0):
    """caixa de parada militar: seca, com a esteira chiando"""
    n = int(0.22 * SR); t = np.arange(n) / SR
    corpo = np.sin(2 * np.pi * (210 * t + 1.0 * (1 - np.exp(-t / 0.015)))) * np.exp(-t / 0.05)
    return np.tanh(1.5 * (0.6 * corpo + S.bp(RNG.standard_normal(n), 1200, 7000) * np.exp(-t / 0.07))) * vel
def ride(vel=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t + RNG.random() * 6) for f in (3150, 4370, 5210, 6830)) * 0.15
    return (s * np.exp(-t / 0.35) + S.hp(RNG.standard_normal(n), 6000) * np.exp(-t / 0.12) * 0.5) * vel

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; GATE_JAN = []
def kick(t, v=1.0, faixa='bumbo', bombeia=True):
    ev(faixa, t, {'bumbod': S.bumbo_duro}.get(faixa, S.bumbo), v)
    if bombeia: KICKS.append(t)
def calado(t): return any(a - 1e-6 <= t < b - 1e-6 for a, b in SILS)
def marcha(c, v=1.0, faixa='bumbo', caixa=0.0, bombeia=True):
    """6/8: dois bumbos por compasso; a caixa de parada em colcheias, com o 'ra-ta-plã' antes do tempo"""
    for x in (0, 1.5):
        if not calado(tp(c, x)): kick(tp(c, x), v * (1.0 if x == 0 else 0.85), faixa, bombeia)
    if caixa:
        for x, a in ((0, 0.5), (0.5, 0.3), (1, 0.35), (1.5, 1.0), (2, 0.3), (2.5, 0.45), (2.75, 0.4)):
            if not calado(tp(c, x)): ev('parada', tp(c, x), caixa_parada, caixa * a, pan=-0.1)
def pedal(c, v=1.0):
    ev('sub', tp(c), sub, em(ch(c)[0], 29), (tp(c + 1) - tp(c)) * 0.98, v)
def baixo_pesado(c, v=1.0):
    for q in range(6):
        t = tp(c, q / 2)
        if not calado(t): ev('baixod', t, S.nota_baixo, em(ch(c, q / 2)[0], 29), (tp(c, q / 2 + 0.5) - t) * 0.8, v * (1.0 if q in (0, 3) else 0.75))
def pad(c, v, ataque=0.4, faixa='pad', meio=None):
    for h in ((0, 1) if meio is None else (meio,)):
        t = tp(c, 1.5 * h); dur = tp(c, 1.5 * h + 1.5) - t; cls = ch(c, 1.5 * h); vs = [em(cls[0], 45)] + sorted(em(p, 57) for p in cls)
        if faixa == 'gate': vs += [vs[1] + 12]; GATE_JAN.append((t, t + dur))
        for m in vs: ev(faixa, t, S.nota_pad, m, dur * 0.99, v, ataque, 1.2 if faixa == 'pad' else 0.15)
def arpejo(c, v):
    for q in range(6):
        vs = sorted(em(p, 62) for p in ch(c, q / 2)); ev('arp', tp(c, q / 2), S.nota_pluck, (vs + [vs[0] + 12])[(0, 1, 2, 3, 2, 1)[q]], v * (1 if q in (0, 3) else 0.75), 0.14, pan=(-0.35, 0.35)[q % 2])
ACID = [0, 0, 12, 0, 0, 12, 0, 7, 0, 0, 12, 0, 12, 0, 7, 12]
def drop(c, intens=1.0, com_ride=False, fr=0.0):
    """o hardstyle por cima da guarânia: 4 bumbos no compasso de 3 (um a cada 0,75 batida), baixo no contratempo"""
    for k in range(4):
        x = 0.75 * k; t = tp(c, x)
        if calado(t): continue
        kick(t, 1.0, 'bumbod'); dt = tp(c, x + 0.75) - t; rz = ch(c, x)[0]
        ev('baixo', t + dt / 2, S.nota_baixo, em(rz, 33), dt / 2 * 0.85, 0.95 * intens)
        ev('aberto', t + dt / 2, S.chimbal, True, 0.6 * intens, pan=-0.15)
        if k % 2: ev('palma', t, S.palma, 1.0)
        if com_ride: ev('ride', t, ride, 0.5 + (0.2 if k == 0 else 0), pan=0.35)
        for q in range(4):
            ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
            n = ACID[(k * 4 + q) % 16]
            ev('acid', t + q * dt / 4, S.nota_acid, em(rz, 41) + n, dt / 4 * 0.85, 0.8, n == 12 or q == 0, 700 + 1500 * fr)
    pad(c, 0.85 * intens, 0.01, 'gate')
    ev('timp', tp(c), S.timpano, em(ch(c)[0], 41), 0.8)
def rufo(c0, c1, v=1.0, n=64):
    t0, t1 = tp(c0), tp(c1)
    for i in range(n):
        fr = i / n; ev('parada', t0 + (t1 - t0) * fr ** 0.75, caixa_parada, v * (0.15 + 0.85 * fr ** 1.4))
    ev('fx', t0, S.subida, t1 - t0, 0.8 * v)
def melodia(faixa, nome, fn, transp=0, vel=1.0, **kw):
    """a melodia medida da voz, tocada junto com ele dentro da seção (dobrando, não substituindo)"""
    a, b = T(nome), T(nome, 1)
    for t, d, m in MEL:
        if a <= t < b and not calado(t): ev(faixa, t, fn, m + transp, max(d, 0.12), vel, **kw)

# --- violão sozinho: nada. Estrofe 1: só um grave escuro
for c in range(C('estrofe1'), C('estrofe1', 1)): pedal(c, 0.55 + 0.25 * (c - 8) / 16); pad(c, 0.25, 0.8)
# --- violão 1: o bumbo de marcha chega, abafado
for c in range(C('violao1'), C('violao1', 1)): fr = (c - 24) / 8; marcha(c, 0.4 + 0.5 * fr, 'bumbof', bombeia=False); pedal(c, 0.8); pad(c, 0.3, 0.8)
# --- estrofe 2: a marcha (bumbo + caixa de parada)
for c in range(C('estrofe2'), C('estrofe2', 1)): fr = (c - 32) / 16; marcha(c, 0.9, 'bumbo', caixa=0.45 + 0.35 * fr); pedal(c, 0.9); pad(c, 0.35, 0.6)
rufo(46, 48, 0.6, 24)
# --- refrão 1: o primeiro coro, ainda marchando (sem drop)
for c in range(C('refrao1'), C('refrao1', 1)):
    marcha(c, 1.0, 'bumbo', caixa=0.9); pedal(c, 1.0); pad(c, 0.6, 0.2); ev('timp', tp(c), S.timpano, em(ch(c)[0], 41), 0.7)
    if (c - 48) % 4 == 0: ev('timp', tp(c), S.gran_cassa, 0.9); ev('pratos', tp(c), S.prato, 0.6)
melodia('coro', 'refrao1', S.nota_coro, 0, 0.5)
# --- violão 2: subida
for c in range(C('violao2'), C('violao2', 1)): marcha(c, 0.7, 'bumbof'); pedal(c, 0.8); pad(c, 0.4, 0.4)
rufo(68, 72, 0.7, 40)
# --- estrofe 3: marcha pesada (bumbo duro, baixo distorcido em colcheias, bigorna)
for c in range(C('estrofe3'), C('estrofe3', 1)):
    marcha(c, 1.0, 'bumbod', caixa=0.8); baixo_pesado(c, 0.9); pad(c, 0.4, 0.3)
    if c % 2 and not calado(tp(c, 1.5)): ev('metal', tp(c, 1.5), S.metal_golpe, 0.8, pan=0.3)
    if c == 72: ev('fx', tp(c), S.impacto, 0.8); ev('pratos', tp(c), S.prato, 0.7)
rufo(86, 87.5, 0.9, 32)
# --- drops 1 e 2 (refrões 2 e 3)
for nome, intens, rd in (('drop1', 0.9, False), ('drop2', 1.0, True)):
    for c in range(C(nome), C(nome, 1)):
        drop(c, intens, rd, (c - C(nome)) / 16)
        if (c - C(nome)) % 4 == 0: ev('timp', tp(c), S.gran_cassa, 1.0); ev('pratos', tp(c), S.prato, 0.8 if c == C(nome) else 0.5)
    ev('fx', T(nome), S.impacto, 1.0)
melodia('coro', 'drop1', S.nota_coro, 0, 0.6); melodia('coro', 'drop1', S.nota_coro, -12, 0.5)
melodia('coro', 'drop2', S.nota_coro, 0, 0.65); melodia('coro', 'drop2', S.nota_coro, -12, 0.55); melodia('coro', 'drop2', S.nota_coro, 12, 0.35)
melodia('lead', 'drop2', S.nota_lead, 12, 0.9); melodia('lead', 'drop2', S.nota_lead, 0, 0.45)
# --- violão 3: respiro, só um pulso
for c in range(C('violao3'), C('violao3', 1)): marcha(c, 0.45, 'bumbof', bombeia=False); pedal(c, 0.6); arpejo(c, 0.3)
# --- estrofe 4: marcha pesada com arpejo
for c in range(C('estrofe4'), C('estrofe4', 1)):
    marcha(c, 1.0, 'bumbod', caixa=0.85); baixo_pesado(c, 0.95); pad(c, 0.4, 0.3); arpejo(c, 0.4 + 0.2 * (c - 112) / 16)
    if c % 2 and not calado(tp(c, 1.5)): ev('metal', tp(c, 1.5), S.metal_golpe, 0.85, pan=0.3)
    if c == 112: ev('fx', tp(c), S.impacto, 0.8); ev('pratos', tp(c), S.prato, 0.7)
rufo(126, 127.5, 0.9, 32)
# --- violão 4: quase silêncio
for c in range(C('violao4'), C('violao4', 1)): pedal(c, 0.5)
# --- estrofes 5 e 6: a subida de 50 s (grave → marcha abafada → marcha → pesada + rufo)
for c in range(C('subida'), C('subida', 1)):
    i = c - 152; fr = i / 32
    pad(c, 0.25 + 0.3 * fr, 0.6)
    if i < 8: pedal(c, 0.6)
    elif i < 16: marcha(c, 0.5 + 0.4 * (i - 8) / 8, 'bumbof', bombeia=False); pedal(c, 0.8)
    elif i < 24: marcha(c, 0.95, 'bumbo', caixa=0.6 + 0.3 * (i - 16) / 8); pedal(c, 0.9); arpejo(c, 0.3)
    else:
        marcha(c, 1.0, 'bumbod', caixa=0.9); baixo_pesado(c, 0.95); arpejo(c, 0.4 + 0.3 * (i - 24) / 8)
        if c % 2 and not calado(tp(c, 1.5)): ev('metal', tp(c, 1.5), S.metal_golpe, 0.85, pan=0.3)
rufo(176, 183.5, 1.0, 120)
# --- o refrão final: drops 3 e 4, a multidão inteira
for nome in ('drop3', 'drop4'):
    for c in range(C(nome), C(nome, 1)):
        drop(c, 1.0, True, 1.0)
        if (c - C(nome)) % (4 if nome == 'drop3' else 2) == 0: ev('timp', tp(c), S.gran_cassa, 1.0); ev('pratos', tp(c), S.prato, 0.9 if c == C(nome) else 0.5)
    ev('fx', T(nome), S.impacto, 1.0)
for i in range(6): kick(tp(199, 0.75 + 0.25 * i), 0.7 + 0.05 * i, 'bumbod')     # metralhadora de bumbo antes do drop 4
for nome in ('drop3', 'drop4'):
    for o, v in ((0, 0.7), (-12, 0.6), (12, 0.45)): melodia('coro', nome, S.nota_coro, o, v)
    melodia('lead', nome, S.nota_lead, 12, 1.0); melodia('lead', nome, S.nota_lead, 0, 0.5)
melodia('lead', 'drop4', S.nota_lead, 24, 0.35)
# --- o golpe final; a gravação some sozinha
t = T('fim'); ev('fim', t, S.gran_cassa, 1.0); ev('fim', t, S.impacto, 1.0); ev('pratos', t, S.prato, 1.0)
for m in [em(ch(212)[0], 29)] + sorted(em(p, 53) for p in ch(212)): ev('fim', t, S.nota_pad, m, 6.0, 0.6, 0.02, 5.0)
KICKS.sort()
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); afinação {AFIN:+.2f} semitom; acordes {list(AC)}', flush=True)
for n, a, b in SECOES: print(f'  {mmss(tp(a))}  {n:9s} c. {a}–{b}  ({3 * 60 / (tp(a + 1) - tp(a)):.0f} bpm; 4 por compasso = {4 * 60 / (tp(a + 1) - tp(a)):.0f})')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)
if len(sys.argv) < 2: sys.exit()

# ---------------------------------------------------------------- render
NA = int(DUR * SR); TT = np.arange(NA) / SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(F32)
def rampa(niveis, padrao=(1, 1)):
    p = [(0, niveis.get(SECOES[0][0], padrao)[0])]
    for n, a, b in SECOES: v = niveis.get(n, padrao); p += [(tp(a) + 0.01, v[0]), (tp(b) - 0.01, v[1])]
    p.append((DUR, p[-1][1])); return np.interp(TT, *zip(*p)).astype(F32)
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0], dtype=F32)
GATE = np.ones(NA, dtype=F32)
for a, b in GATE_JAN:
    i0, i1 = int(a * SR), min(NA, int(b * SR)); x = (TT[i0:i1] - a) / (b - a) * 8
    GATE[i0:i1] = PADRAO[x.astype(int) % 8] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(F32)
CALA = np.ones(NA, dtype=F32)
for a, b in SILS:
    i0, i1 = int(a * SR), int(b * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
def render(nome):
    x = np.zeros((NA, 2), dtype=F32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        y = np.asarray(fn(*args), dtype=F32)
        if t0 < DUR - 0.01: S.somar(x, y, t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def sc(x, prof, solta=0.1): return S.sidechain(x, KICKS, prof, solta).astype(F32)
def le(nome):
    x, sr = sf.read(str(DADOS / f'{nome}.wav'), dtype='float32', frames=NA); assert sr == SR
    return np.pad(x, ((0, NA - len(x)), (0, 0))) if len(x) < NA else x
mix = np.zeros((NA, 2), dtype=F32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, cala=True):
    global mix, envio
    x = np.asarray(x, dtype=F32); x = x * F32(ganho_ref(x, ref_db))
    if cala: x *= CALA[:, None]
    mix += x
    if rev: envio += rev * x
# --- a voz do Vandré, 1:1 (realçada, nivelada de leve) e a multidão: cópias atrasadas, sem mexer na altura
print('voz…', flush=True)
voz = S.pico(S.hp(le('vocals'), 100), 3000, 2.5, 0.8).astype(F32)
nv = np.sqrt(S.lp(np.mean(voz ** 2, 1).astype(np.float64), 6).clip(1e-10)); ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
voz = (voz * np.minimum(2.0, (nv / ref) ** -0.35)[:, None]).astype(F32)
cont = np.clip(np.log10(nv[::441] / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(F32); del nv
def duck(x, prof): return x * (1 - prof * DUCK_C)[:, None]
voz *= F32(ganho_ref(voz, -12.0)); mix += voz; envio += F32(0.3) * voz
ATRASOS = (0.017, 0.029, 0.041, 0.053, 0.067, 0.079, 0.097, 0.113)   # s: gente cantando junto, cada um um tico atrás
mult = np.zeros((NA, 2), dtype=F32); vm = voz.mean(1)
for nome, n, g in (('refrao1', 2, 0.5), ('drop1', 4, 0.75), ('drop2', 6, 0.9), ('drop3', 8, 1.0), ('drop4', 8, 1.0)):
    i0, i1 = int(T(nome) * SR), int(T(nome, 1) * SR); jan = np.ones(i1 - i0, dtype=F32); r = int(0.3 * SR)
    jan[:r] = np.linspace(0, 1, r); jan[-r:] = np.linspace(1, 0, r)
    for k in range(n):
        d = int(ATRASOS[k] * SR); pan = (0.35 + 0.08 * k) * (1 if k % 2 else -1); s = vm[i0 - d:i1 - d] * jan * F32(g / np.sqrt(n))
        mult[i0:i1, 0] += s * F32(np.sqrt((1 - pan) / 2)); mult[i0:i1, 1] += s * F32(np.sqrt((1 + pan) / 2))
del voz, vm
mult = S.lp(S.hp(mult, 180), 6000).astype(F32); entra(mult, -15, 0.9, cala=False); del mult
# --- o violão da gravação (com o grave aparado nos drops, pra não brigar com o bumbo)
print('violão…', flush=True)
vio = le('other'); vio = (S.hp(vio, 90) * rampa({**{n: (0.75, 0.75) for n in DROPS}, 'violao0': (1.7, 1.7), 'violao3': (1.5, 1.5), 'violao4': (1.5, 1.5)})[:, None]).astype(F32)
vio = sc(vio, 0.25); vio *= F32(ganho_ref(vio, -18.5)); mix += vio; envio += F32(0.2) * vio; del vio
print('faixas…', flush=True)
V_PAD = rampa({'estrofe1': (0.5, 0.8), 'violao0': (0, 0)})
entra(duck(sc(S.lp(render('pad'), 2500) * V_PAD[:, None], 0.5), 0.3), -23, 0.5)
entra(duck(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], 0.35), -20, 0.35)
entra(sc(S.hp(S.formante_aah(render('coro')), 200), 0.3), -19.5, 0.8)
entra(sc(S.delay_pingpong(S.hp(render('lead'), 250), PER * 3 / 4, 0.25, corte=5000), 0.35), -17.5, 0.4)
entra(duck(sc(S.delay_pingpong(S.hp(render('arp'), 200), PER * 3 / 4, 0.3, corte=4000), 0.45), 0.3), -23, 0.35)
entra(duck(sc(S.hp(render('acid'), 120), 0.6, 0.07), 0.3), -23, 0.1)
entra(sc(S.lp(render('baixo'), 2500), 0.8, 0.07), -17.5)
x = render('baixod'); x = np.tanh(3.0 * x / (np.abs(x).max() + 1e-9)).astype(F32); entra(sc(S.lp(x, 1800), 0.7, 0.09), -19); del x
entra(sc(S.lp(render('sub'), 300), 0.5), -20)
entra(render('bumbod'), -14)
entra(render('bumbo'), -15.5)
entra(S.lp(render('bumbof'), 280), -19)
entra(render('parada'), -21, 0.25)
entra(S.lp(render('timp'), 4000), -20, 0.4)
entra(render('metal'), -25, 0.5)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -30)
entra(render('aberto'), -27, 0.1)
entra(render('ride'), -29, 0.1)
entra(render('pratos'), -24, 0.2)
entra(S.lp(render('fx'), 9000), -23, 0.2)
x = render('fim'); entra(x, -17, 0.6, cala=False); del x
print('sala…', flush=True)
entra(S.reverb(envio, seg=3.5, escuro=6500, pre=0.03), -19, cala=False); del envio
# o volume geral conta a história: o violão sozinho e a estrofe 1 no tamanho deles; os drops no talo
mix *= rampa({'violao0': (1, 1), 'estrofe1': (0.85, 0.88), 'violao1': (0.85, 0.9), 'estrofe2': (0.9, 0.92), 'refrao1': (0.95, 0.95),
              'violao2': (0.85, 0.9), 'estrofe3': (0.92, 0.95), 'violao3': (0.9, 0.9), 'estrofe4': (0.92, 0.95),
              'violao4': (0.9, 0.9), 'subida': (0.78, 0.95)})[:, None]
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s; pico {np.abs(mix).max():.2f}')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:9s} {db(tp(a) + 0.02, min(DUR, tp(b)) - 0.02):6.1f} dB')
