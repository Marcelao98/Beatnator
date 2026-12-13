"""Aqualung CURTA: a irmã toda eletrônica da versão longa (../aqualung/, v1 aprovada). 135,9 bpm do começo ao fim, sem a banda:
do original ficam as seis notas do riff (guitarra do Martin Barre, nota por nota) e PEDAÇOS da voz do Ian Anderson, colados
no tempo da pista e repetidos como lembrança ("park bench", "sun streaking cold", "old man", "alone"), nunca esticados.
Os dois drops são os da longa.  intro 32 pulsos → groove 32 → respiro 32 → subida 32 (4 de silêncio: "Hey, Aqualung") →
drop 1 128 → respiro 32 → subida 16 (2 de silêncio) → drop 2 128 → final 20.   Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, tempfile, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; DADOS = AQUI.parent / 'aqualung/dados'; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S, pista as PI
SR = S.SR; F32 = np.float32; RNG = np.random.default_rng(1971); em = PI.em
N = {n: i for i, n in enumerate('C Db D Eb E F Gb G Ab A Bb B'.split())}
def ac(n): r = N[n.rstrip('m')]; return r, [r, (r + (3 if n.endswith('m') else 4)) % 12, (r + 7) % 12]
def seq(txt, rep=1): return [ac(x) for x in txt.split() for _ in range(rep)]
FRASE_A = seq('Gm Gm Db Db Eb Eb F F Gb Db Eb Db B D Gm Gm', 2); FRASE_B = seq('Gm Eb F Gm Gm Eb F D', 4)

BPM = 135.9; PD = 60 / BPM; PS = PD * 3 / 4
H_RESP = seq('Gm F F F C Cm Gm Gm Gm F F F Eb Eb D D', 2); H_SUB = seq('Gm', 16) + seq('Eb F', 4) + seq('D', 8)
FORMA = [('intro', seq('Gm', 32)), ('groove', seq('Gm Eb F Gm Gm Eb F D', 4)), ('respiro', H_RESP), ('subida', H_SUB), ('drop1', FRASE_A * 2 + FRASE_B * 2),
         ('respiro2', seq('C Cm Gm Gm C Cm Gm Gm Gm F F F Eb Eb D D', 2)), ('subida2', seq('Eb F', 4) + seq('D', 8)), ('drop2', FRASE_A * 2 + FRASE_B * 2), ('final', seq('Gm', 20))]
SEC = []; HP = []; LIM = {}
for n, h in FORMA: LIM[n] = (len(SEC), len(SEC) + len(h)); SEC += [n] * len(h); HP += h
KF = len(SEC); T0 = 0.03; DUR = T0 + KF * PD + 2.0
def tb(k): return T0 + k * PD
def K(n, p=0): return LIM[n][p]
SILS = [(tb(K('subida', 1) - 4), tb(K('subida', 1))), (tb(K('subida2', 1) - 2), tb(K('subida2', 1)))]
VOZ, _ = sf.read(str(DADOS / 'vocals.wav'), dtype='float32'); GUI, _ = sf.read(str(DADOS / 'other.wav'), dtype='float32', stop=int(14 * SR))
def corte(src, a, z, vel=1.0, ent=0.004, solta=0.03):
    y = src[int(a * SR):int(z * SR)].copy(); e = max(2, int(ent * SR)); s = int(solta * SR)
    y[:e] *= np.linspace(0, 1, e, dtype=F32)[:, None]; y[-s:] *= np.linspace(1, 0, s, dtype=F32)[:, None]; return y * F32(vel)
HEY = (63.28, 65.02); HEY2 = (360.42, 362.0); AQUA = (64.34, 65.0); SO_HEY = (63.28, 64.18)
F = dict(banco=(13.50, 14.85), banco2=(324.0, 325.45), park=(324.46, 325.45), sol=(68.24, 70.35), velho=(71.35, 73.98), vaga=(72.26, 73.98), lonely=(73.12, 73.98),
         feeling=(103.93, 105.5), alone=(104.50, 105.5), alone2=(187.02, 187.88), amigo=(296.06, 298.2), friend=(297.1, 298.2))
def fala(nome, vel=1.0, ini=0.0, dur=None):
    """um pedaço da voz, no tempo dela, com o volume nivelado (no disco, a voz mansa é uns 6 dB mais baixa que a rosnada)"""
    a, z = F[nome]; y = corte(VOZ, a + ini, min(z, a + ini + dur) if dur else z, 1.0, .012, .02 if dur else .07)
    h = np.mean(y ** 2, 1); return y * F32(vel * .12 / (np.sqrt(np.mean(h[h > .05 * h.max()])) + 1e-6))
RIFF_T = [5.015, 5.265, 5.515, 5.765, 6.0, 6.47, 6.80]; RIFF_P = [0, .5, 1, 1.5, 2, 3]; RIFF_D = [.46, .46, .46, .46, .7, .5]
RIFF_M = [50, 43, 46, 48, 49, 48]                                     # ré sol sib dó dó# dó
# ---------------------------------------------------------------- eventos
EV = defaultdict(list); KICKS = []; GATE_JAN = []
def ev(f, t, fn, *a, pan=0.0, g=1.0): EV[f].append((t, fn, a, pan, g))
def kick(t, v=1.0, f='bumbo'): ev(f, t, S.bumbo_duro if f == 'bumbod' else S.bumbo, v); KICKS.append(t)
def rola(t, dt, b, v=0.95):
    for q in (1, 2, 3): ev('baixo', t + q * dt / 4, S.nota_baixo, em(b, 33), dt / 4 * 0.8, v)
def pad(t, d, b, cls, v=0.7, at=0.4):
    ev('pad', t, S.nota_pad, em(b, 43), d, 0.55 * v / .7, at, 1.3)
    for m in sorted(em(p, 57) for p in cls): ev('pad', t, S.nota_pad, m, d, v, at, 1.4)
def muda(k): return k in INI or HP[k] != HP[k - 1]
INI = {a for a, _ in LIM.values()}
def ate(k):
    """quanto dura o acorde que começa em k"""
    z = k + 1
    while z < KF and SEC[z] == SEC[k] and HP[z] == HP[k]: z += 1
    return tb(z) - tb(k)
def riff(k, dobra=(12,), real=True, v=1.0):
    """o riff num compasso do drop: guitarra sintetizada + a do Martin Barre, nota por nota + leads em outras oitavas"""
    for i, (p, d, m) in enumerate(zip(RIFF_P, RIFF_D, RIFF_M)):
        t = tb(k + p); ev('guitarra', t, S.nota_guitarra, m, d * PD, v)
        for o in dobra: ev('lead', t, S.nota_lead, m + o, d * PD * 0.95, v * (1.0 if o == 12 else 0.55))
        if real: ev('barre', t - 0.004, corte, GUI, RIFF_T[i], min(RIFF_T[i + 1], RIFF_T[i] + (RIFF_P[i + 1] - p if i < 5 else 1) * PD), v)

for k in range(KF):
    n = SEC[k]; a, z = LIM[n]; i = k - a; fr = i / max(1, z - a - 1); t = tb(k); dt = PD; b, cls = HP[k]; j = i % 4
    if any(x - 1e-6 <= t < y - 1e-6 for x, y in SILS): continue
    if n in ('drop1', 'drop2'):
        d2 = n == 'drop2'; B_ = i >= 64; p = i % 32
        kick(t, 1.0, 'bumbod'); ev('aberto', t + dt / 2, S.chimbal, True, 0.6, pan=-.15)
        if j % 2: ev('palma', t, S.palma, 1.0)
        for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, 0.35 + .3 * (q == 2), pan=.25)
        if d2 or B_: ev('ride', t, PI.ride, 0.5 + .2 * (j == 0), pan=.35)
        if p == 0: ev('pratos', t, S.prato, 0.9); ev('grancassa', t, S.gran_cassa, 1.0)
        rola(t, dt, b, 1.0)
        ter = (cls[1] - b) % 12; linha = [0, 12, 0, 7, 0, 12, ter, 0, 0, 12, 7, 0, 12, 0, ter, 7]
        for q in range(4):
            nn = linha[(j * 4 + q) % 16]; ev('acid', t + q * dt / 4, S.nota_acid, em(b, 45) + nn, dt / 4 * .85, 0.8, nn == 12 or q == 0, 700 + 2000 * fr)
        if muda(k):
            for m in sorted(em(x, 57) for x in cls): ev('gate', t, S.nota_pad, m, ate(k) * .99, 0.85, 0.01, 0.15)
            GATE_JAN.append((t, t + ate(k), max(1, round(ate(k) / PD))))
            if d2 or B_:
                for q, m in enumerate(sorted(em(x, 64) for x in cls)): ev('coro', t, S.nota_coro, m, ate(k) * .95, 0.5, pan=(q - 1) * .5)
        if not B_:
            if p in (0, 28): riff(k, (12, 24, 0) if d2 else (12,))
            elif p < 28 and muda(k):                                 # os acordes do refrão em golpes de guitarra
                L = round(ate(k) / PD)
                for q, d in ((0, 1.3), (1.5, .4), (2.5, .9)) if L >= 4 else ((0, .9), (1.5, .4)): ev('guitarra', tb(k + q), S.nota_guitarra, em(b, 37), d * PD, 0.85)
        elif muda(k) : ev('guitarra', t, S.nota_guitarra, em(b, 37), min(ate(k), 4 * PD) * .9, 0.6)

    elif n in ('intro', 'groove'):
        g = n == 'groove'
        if i % 4 == 0 and (g or i % 8 == 0 or i >= 16):              # o riff abafado que vai se abrindo
            for q, d, m in zip(RIFF_P, RIFF_D, RIFF_M): ev('riffa', tb(k + q), S.nota_lead, m, d * dt, 1.0); ev('riffa', tb(k + q), S.nota_lead, m + 12, d * dt, 0.5)
        if not g and i >= 16: kick(t, .4 + .5 * fr, 'bumbof'); ev('chimbal', t + dt / 2, S.chimbal, False, .3, pan=.25)
        if g:
            kick(t, .95); ev('aberto', t + dt / 2, S.chimbal, True, .45, pan=-.15); rola(t, dt, b, .9)
            if j % 2: ev('palma', t, S.palma, .8)
            if i >= 16:
                for q in range(4): ev('chimbal', t + q * dt / 4, S.chimbal, False, .3 + .25 * (q == 2), pan=.25)
        if muda(k) and (g or i == 0): pad(t, min(ate(k), 16 * PD), b, cls, .5, .8)
    elif n in ('respiro', 'respiro2'):
        if muda(k): pad(t, ate(k), b, cls, .8, .4); ev('sub', t, PI.sub, em(b, 28), ate(k) * .95, .7)
        if muda(k) and (i >= 16 or n == 'respiro2'): [ev('coro', t, S.nota_coro, m, ate(k) * .95, .45, pan=(q - 1) * .5) for q, m in enumerate(sorted(em(x, 64) for x in cls))]
        ev('arp', t + dt / 2, S.nota_pluck, sorted(em(x, 74) for x in cls)[i % 3], .45, .35, pan=.4 if j % 2 else -.4)
        if n == 'respiro2' and i >= 16: kick(t, .4 + .4 * (i - 16) / 16, 'bumbof')
    elif n in ('subida', 'subida2'):
        kick(t, .6 + .4 * fr, 'bumbof' if n == 'subida' and i < 8 else 'bumbo'); L = z - a
        if i >= L - 12: kick(t + dt / 2, .8)
        ev('aberto', t + dt / 2, S.chimbal, True, .25 + .3 * fr, pan=-.15)
        if muda(k): pad(t, min(ate(k), (SILS[0][0] if n == 'subida' else SILS[1][0]) - t), b, cls, .7, .2)
        for q in range(4):
            idx = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 5, 5, 4, 3, 2][(j * 4 + q) % 16] if i < L - 8 else [4, 4, 5, 5][q]
            ev('picote', t + q * dt / 4, corte, GUI, RIFF_T[idx], RIFF_T[idx] + dt / 4 * (.9 if i < L - 8 else .6), .6 + .4 * fr, .003, .012)
        seqa = sorted(em(x, 62) for x in cls)
        for q in range(4): ev('arp', t + q * dt / 4, S.nota_pluck, (seqa + [seqa[0] + 12])[q], .5, .12, pan=.35 * (1 if q % 2 else -1))
# ---- os temas dos drops: (pulso, duração, nota) em 8 compassos
TEMA_A = [(4, 1.5, 65), (5.5, .5, 63), (6, 2, 61), (8, 1.5, 63), (9.5, .5, 65), (10, 2, 67), (12, 1.5, 69), (13.5, .5, 67), (14, 2, 65),
          (16, 1.5, 66), (17.5, .5, 65), (18, 2, 61), (20, 1.5, 63), (21.5, .5, 65), (22, 2, 61), (24, 2, 63), (26, 2, 62)]
TEMA_B = [(0, .5, 74), (.5, .5, 67), (1, .5, 70), (1.5, .5, 72), (2, 1, 73), (3, 1, 72), (4, 1.5, 70), (5.5, .5, 67), (6, 1, 70), (7, 1, 72),
          (8, 1.5, 69), (9.5, .5, 65), (10, 1, 69), (11, 1, 72), (12, 1.5, 70), (13.5, .5, 69), (14, 2, 67),
          (16, .5, 74), (16.5, .5, 67), (17, .5, 70), (17.5, .5, 72), (18, 1, 73), (19, 1, 72), (20, 1.5, 70), (21.5, .5, 72), (22, 1, 74), (23, 1, 75),
          (24, 1.5, 77), (25.5, .5, 75), (26, 1, 74), (27, 1, 72), (28, 3.5, 74)]
def tema(notas, k0, transp=0, v=1.0):
    for p, d, m in notas: ev('lead', tb(k0 + p), S.nota_lead, m + transp, d * PD * .93, v)
D1, D2 = K('drop1'), K('drop2')
tema(TEMA_A, D1 + 32, 0, .8)
for k0 in (D2, D2 + 32): tema(TEMA_A, k0, 0, .85); tema(TEMA_A, k0, 12, .4)
for k0 in (D1 + 64, D1 + 96): tema(TEMA_B, k0); tema(TEMA_B, k0, -12, .5)
for k0 in (D2 + 64, D2 + 96): tema(TEMA_B, k0); tema(TEMA_B, k0, -12, .55); tema(TEMA_B, k0, 12, .4)
for k0 in (D1 + 64, D1 + 80, D1 + 96, D1 + 112, D2 + 64, D2 + 80, D2 + 96, D2 + 112): riff(k0, ())    # a guitarra de verdade abre cada frase
# ---- a voz nos drops: o grito no silêncio e os picotes
ev('grito', SILS[0][0] + 0.05, corte, VOZ, *HEY, 1.0, 0.02, 0.06); ev('grito', SILS[1][0] + .02, corte, VOZ, *SO_HEY, 1.0, 0.02, 0.06)
ev('chop', tb(D1 + 60), corte, VOZ, *HEY2, 0.9, 0.02, 0.06)
for k0 in (D2 + 16, D2 + 48): ev('chop', tb(k0), corte, VOZ, *HEY, 1.0, 0.02, 0.06)
for k0 in (D2 + 64, D2 + 80, D2 + 96, D2 + 112):
    for p, o, l in ((4, 0, .2), (4.5, 0, .2), (5, 0, .2), (5.5, .0, .64)): ev('chop', tb(k0 + p), corte, VOZ, AQUA[0] + o, AQUA[0] + o + l, 0.9, 0.006, 0.02)
for i in range(12): ev('chop', tb(D2 + 124 + i / 4) , corte, VOZ, 63.33, 63.33 + .1, .5 + .04 * i, .004, .015)        # "Hey" em metralhadora, e o vazio


# ---- a voz como lembrança: (seção, pulso, pedaço, volume). 'voz' = seca, na cara; 'eco' = longe, com repetição
def v(sec, p, nome, vel=1.0, f='voz', **k): ev(f, tb(K(sec) + p), fala, nome, vel, k.get('ini', 0.0), k.get('dur'))
v('intro', 16, 'banco', .8, 'eco'); v('intro', 24, 'park', .7, 'eco'); v('intro', 28, 'park', .9, 'eco')
v('groove', 4, 'banco'); v('groove', 12, 'park', .9); v('groove', 20, 'banco2'); v('groove', 24, 'park', .9)
for q in range(4): v('groove', 28 + q * .5, 'park', .6 + .1 * q, dur=.19)
v('respiro', 0, 'sol', 1, 'eco'); v('respiro', 8, 'velho', 1, 'eco'); v('respiro', 16, 'feeling', 1, 'eco')
for p, g in ((20, .95), (24, .8), (28, .65)): v('respiro', p, 'alone', g, 'eco')
for p in (4, 8, 12, 16): v('subida', p, 'alone2', .75)
for q in range(8): v('subida', 20 + q / 2, 'alone2', .5 + .04 * q, dur=.19)
for q in range(16): v('subida', 24 + q / 4, 'alone2', .45 + .03 * q, dur=.095)
for p in (92, 124): v('drop1', p, 'alone2', .9, 'eco')
v('respiro2', 0, 'velho', 1, 'eco'); v('respiro2', 8, 'vaga', .95, 'eco'); v('respiro2', 12, 'lonely', .85, 'eco'); v('respiro2', 14, 'lonely', .7, 'eco')
v('respiro2', 16, 'amigo', 1, 'eco'); v('respiro2', 22, 'friend', .8, 'eco'); v('respiro2', 26, 'alone', .9, 'eco'); v('respiro2', 28, 'alone', .9, 'eco'); v('respiro2', 30, 'alone', .9, 'eco')
for p in (0, 4): v('subida2', p, 'park', .8)
for q in range(4): v('subida2', 8 + q / 2, 'park', .6 + .08 * q, dur=.19)
for q in range(16): v('subida2', 10 + q / 4, 'park', .45 + .03 * q, dur=.095)
v('drop2', 32, 'banco2', 1.0)
def rufo(t0, t1, v=1.0, n=48):
    for i in range(n): fr = i / n; ev('rufo', t0 + (t1 - t0) * fr ** .8, S.caixa, v * (.15 + .85 * fr ** 1.4))
for n, (t1, _), q in (('subida', SILS[0], 14), ('subida2', SILS[1], 14)): rufo(t1 - q * PD, t1); ev('fx', tb(K(n)), S.subida, t1 - tb(K(n)), .9)
ev('fx', tb(0), S.subida, tb(K('groove')) - tb(0), .35)
for n, g in (('groove', .7), ('respiro', .7), ('drop1', 1), ('respiro2', .7), ('drop2', 1), ('final', .9)): ev('fx', tb(K(n)), S.impacto, g); ev('pratos', tb(K(n)), S.prato, .7)
for n in ('drop1', 'drop2'): ev('fx', tb(K(n) + 64), S.impacto, .9)
# ---- o fim: o riff seco, duas vezes, um golpe, e a última palavra sozinha
k0 = K('final'); riff(k0, (12,)); riff(k0 + 4, (12, 24, 0))
for p in (0, 4): ev('grancassa', tb(k0 + p), S.gran_cassa, .9)
ev('grancassa', tb(k0 + 8), S.gran_cassa, 1.0); ev('pratos', tb(k0 + 8), S.prato, .8); ev('guitarra', tb(k0 + 8), S.nota_guitarra, 43, 2.2 * PD, 1.0); v('final', 11, 'alone', 1, 'eco')
KICKS.sort()

mmss = lambda t: f'{int(t // 60)}:{int(t % 60):02d}'
CAPS = dict(intro='O riff abafado', groove='O banco da praça', respiro='Sun streaking cold', subida='Subida', drop1='Drop 1', respiro2='O velho', subida2='Subida', drop2='Drop 2', final='Sozinho')
(AQUI / 'descricao-youtube.txt').write_text("""Aqualung (trance)

A Aqualung virando trance pesado: do original ficam as seis notas do riff, na guitarra do Martin Barre, e
pedaços da voz do Ian Anderson repetidos como lembrança. A voz não foi esticada.

""" + '\n'.join(f'{mmss(tb(K(n)))} {c}' for n, c in CAPS.items()) +
    '\n\nMúsica: "Aqualung" (Ian Anderson / Jennie Anderson), Jethro Tull, álbum Aqualung, 1971 (gravação original).\n')
print(f'{DUR:.0f} s ({mmss(DUR)}); {BPM} bpm')
for n, (a, z) in LIM.items(): print(f'  {mmss(tb(a))} {n:8s} pulsos {a}–{z}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)
if sys.argv[1] == '--descricao': sys.exit()
# ---------------------------------------------------------------- render (mix e envio no disco: a máquina tem 7 GB)
NA = int(DUR * SR) + SR; TT = (np.arange(NA) / SR).astype(F32); TMP = tempfile.TemporaryDirectory(dir=AQUI)
def disco(n): return np.memmap(f'{TMP.name}/{n}', F32, 'w+', shape=(NA, 2))
mix = disco('mix'); envio = disco('envio')
def rampa(d):
    p = [(0, d['intro'][0])]
    for n, (a, z) in LIM.items(): p += [(tb(a) + .01, d[n][0]), ((tb(z) if n != 'final' else DUR) - .01, d[n][-1])]
    return np.interp(TT, *zip(*p)).astype(F32)
def curva(p): xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(F32)
def por_canal(fn, x): return np.stack([np.asarray(fn(x[:, c:c + 1]), F32)[:, 0] for c in range(2)], 1)    # um canal por vez: metade da memória
CALA = np.ones(NA, F32)
for a, z in SILS: i0, i1 = int(a * SR), int(z * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
GATE = np.ones(NA, F32); PADR = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], F32)
for a, z, L in GATE_JAN: i0, i1 = int(a * SR), int(z * SR); x = (TT[i0:i1] - a) / PD * 4; GATE[i0:i1] = PADR[np.clip(x, 0, None).astype(int) % 16] * ((x % 1) < .78)
GATE = np.clip(S.lp(GATE, 250), 0, 1).astype(F32)
def render(nome):
    x = np.zeros((NA, 2), F32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        y = np.asarray(fn(*args), F32); i = int(t0 * SR)
        if y.ndim == 2: k = min(len(y), NA - i); x[i:i + k] += y[:k] * g
        else: S.somar(x, y, t0, pan, g)
    return x
def ref(x, db):
    k = int(.1 * SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, NA, k)]); at = en[en > .01 * en.max()] if en.max() > 0 else np.ones(1)
    return F32(10 ** (db / 20) / (np.sqrt(np.mean(at)) + 1e-12))
VP = rampa(dict(intro=(.7, .85), groove=(.85, .92), respiro=(.75, .8), subida=(.65, .95), drop1=(1, 1), respiro2=(.75, .85), subida2=(.75, 1), drop2=(1, 1), final=(1, 1))) * CALA
def sc(x, p, solta=.12): return por_canal(lambda c: S.sidechain(c, KICKS, p, solta), x)
def entra(x, db, rev=0.0, pista=True):
    g = ref(x, db); x = np.asarray(x, F32); x *= g
    if pista: x *= VP[:, None]
    mix[:] += x
    if rev: envio[:] += rev * x


print('voz…', flush=True)
def sala(x, **k): return por_canal(lambda c: S.reverb(np.repeat(c, 2, 1), **k), x)
trata = lambda x: por_canal(lambda c: S.pico(S.hp(c, 130), 3000, 2.5, .8), x)
g = trata(render('grito')); g *= ref(g, -11.5); vz = trata(render('voz')); vz *= ref(vz, -13.0); ec = trata(render('eco')); ec *= ref(ec, -13.0)
nv = np.sqrt(S.lp(np.mean((g + vz + ec) ** 2, 1), 6).clip(1e-10)); DUCK = np.clip(nv / np.percentile(nv[nv > .05 * nv.max()], 60), 0, 1).astype(F32); del nv
def duck(x, p): x *= (1 - p * DUCK)[:, None]; return x
mix[:] += g + vz + ec + (S.delay_pingpong(ec, 1.5 * PD, .5, 5, 3200) - ec).astype(F32) * F32(.6); mix[:] += sala(g + vz * F32(.7) + ec * F32(1.6), seg=3.8, escuro=6200, pre=.045) * F32(.3); del g, vz, ec
print('faixas…', flush=True)
def entre(*p): return curva([(0, p[0][1])] + [x for n, f0, f1 in p for x in ((tb(K(n)) + .01, f0), (tb(K(n, 1)) - .01, f1))] + [(DUR + 2, p[-1][2])])
C_ARP = entre(('intro', 900, 900), ('respiro', 900, 2500), ('subida', 600, 8000), ('drop1', 6000, 6000), ('respiro2', 900, 3000), ('subida2', 1500, 9000), ('final', 6000, 6000))
C_PIC = entre(('intro', 500, 500), ('subida', 500, 9000), ('respiro2', 800, 800), ('subida2', 900, 9000)); C_RA = entre(('intro', 220, 1100), ('groove', 1100, 4500))
x = render('riffa'); entra(sc(por_canal(lambda c: S.lp_var(c, C_RA, q=1.5), x), .4), -17, .3); del x
x = render('picote'); entra(sc(por_canal(lambda c: S.lp_var(c, C_PIC, q=1.4), x), .35), -17, .3); del x
x = render('chop'); entra(por_canal(lambda c: S.pico(S.hp(c, 150), 3000, 3, .8), x), -14, .45); del x
x = render('barre'); entra(por_canal(lambda c: S.pico(S.hp(c, 120), 2500, 2.5, .8), x), -13.5, .2); del x
x = render('guitarra'); entra(sc(por_canal(lambda c: S.distorcao(c, 14.0, 5600), x), .35), -14.5, .12); del x
x = render('lead'); entra(sc(S.delay_pingpong(por_canal(lambda c: S.hp(c, 250), x), .75 * PD, .26, 4, 6000).astype(F32), .4), -15.8, .35); del x
x = render('arp'); entra(duck(sc(por_canal(lambda c: S.lp_var(S.hp(c, 200), C_ARP, q=1.4), x), .45), .4), -22.5, .35); del x
x = render('pad'); entra(duck(sc(por_canal(lambda c: S.lp(c, 3800), x), .5), .45), -22, .5); del x
x = render('gate'); x = sc(por_canal(lambda c: S.hp(c, 150), x), .35); x *= GATE[:, None]; entra(duck(x, .4), -20.5, .35); del x
x = render('coro'); entra(duck(sc(por_canal(lambda c: S.hp(S.formante_aah(c), 200), x), .4), .35), -22.5, .7); del x
x = render('acid'); entra(sc(por_canal(lambda c: S.hp(c, 120), x), .6, .08), -22.5, .1); del x
x = render('baixo'); entra(sc(por_canal(lambda c: S.lp(c, 2500), x), .85, .08), -17); del x
x = render('sub'); entra(sc(por_canal(lambda c: S.lp(c, 240), x), .45), -18.5); del x
for n, db, rev, cor in (('bumbod', -14, 0, 0), ('bumbo', -15, 0, 0), ('bumbof', -19, 0, 300), ('grancassa', -17, .3, 0), ('rufo', -21.5, .2, 0),
                        ('palma', -21.5, .2, 0), ('chimbal', -29.5, .05, 11000), ('aberto', -27.5, .1, 0), ('ride', -28.5, .1, 0), ('aro', -23, .3, 0), ('pratos', -24.5, .2, 0), ('fx', -23.5, .2, 9000)):
    x = render(n); entra(por_canal(lambda c: S.lp(c, cor), x) if cor else x, db, rev, pista=n not in ('fx', 'pratos', 'grancassa')); del x
assert not EV, list(EV)
print('sala…', flush=True)
x = sala(np.array(envio), seg=3.6, escuro=6800, pre=.03) * CALA[:, None]; x *= ref(x, -20); mix[:] += x; del x
mix *= rampa(dict(intro=(.8, .85), groove=(.86, .9), respiro=(.78, .8), subida=(.72, .9), drop1=(1, 1), respiro2=(.78, .82), subida2=(.8, .92), drop2=(1.03, 1.06), final=(.95, .95)))[:, None]
# master: o mesmo do motor (S.master), um canal por vez
m = por_canal(lambda c: S.hp(c, 28), mix); nivel = np.sqrt(S.lp(np.mean(m ** 2, 1), 8).clip(1e-9)).astype(F32); m *= np.minimum(1, (nivel / np.percentile(nivel[::20], 90)) ** -.35).astype(F32)[:, None]; del nivel
m = np.tanh(1.3 * m / np.abs(m).max()) / np.tanh(F32(1.3))
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
for i in range(0, NA, SR * 30): w.writeframes((m[i:i + SR * 30] * 32767 * .9).astype(np.int16).tobytes())
w.close(); db = lambda a, z: 10 * np.log10(np.mean(m[int(a * SR):int(z * SR)] ** 2) + 1e-12)
print('ok', sys.argv[1], f'{NA / SR:.1f} s; pico {np.abs(m).max():.2f}')
for n, (a, z) in LIM.items(): print(f'  {mmss(tb(a))} {n:8s} {db(tb(a) + .02, tb(z) - .02):6.1f} dB')
for a, z in SILS: print(f'  silêncio com o grito {mmss(a)} {db(a + .03, z - .02):.1f} dB')
TMP.cleanup()
