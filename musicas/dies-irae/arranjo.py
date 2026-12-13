"""Dies irae (Verdi, Messa da Requiem) REPENSADO como dark/hard techno, 145 bpm (A Beat of Hope).
Mesmo método da Lacrimosa – Eclipse v2: os temas viram matéria-prima e a forma é a da pista.
  martelos (c. 1–2)          -> abertura fria e o impacto dos drops (gran cassa nos contratempos, como o Verdi escreveu)
  escalas das cordas (c. 3–4) -> o riff (synth ácido em semicolcheias), filtro abrindo e fechando ao longo da faixa
  "Dies irae, dies illa" (5–8) -> acordes de coro no groove, o coro de verdade no breakdown, o lead nos drops
  c. 31–38 (sequência cromática subindo) -> build 1;   c. 21–28 "Solvet saeclum" -> respiro
  c. 54–61 (p) -> breakdown 2;   c. 74–88 (o pulso pp, "Quantus tremor") + c. 45 (escala subindo) -> build 2
  c. 46–53 (ff) -> 2ª metade do drop 2;   c. 9–12 -> fim nos martelos
1 compasso da partitura = 1 compasso 4/4 da pista; semínima = 1 tempo.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor')); sys.path.insert(0, str(AQUI))
import sinte as S
import partitura as PT

BPM = 145.0
TEMPO = 60 / BPM
COMP = 4 * TEMPO

# ---------------------------------------------------------------- a forma
# a=escalas da partitura (riff)  A=escalas, ou o loop do c. 3 quando o compasso não tem  m=martelos  g=gran cassa
# c=coro cantando  q=acordes de coro  z=coro picotado  p=pad  e=cordas (trêmulos)  t=tema num pluck  u=pulso (c. 74–88)
# l=lead  L=lead + 8ª  b=baixo  k=bumbo  K=bumbo fraco  h=chimbal  o=chimbal aberto  x=palma  s=shaker  r=rumble  R=ride
FORMA = [
    ('abertura',    [1, 2],                        'mg'),
    ('intro',       [3, 4] * 4,                    'ap'),
    ('intro',       [3, 4] * 4,                    'apr'),
    ('groove',      [3, 4] * 4,                    'apbkr'),
    ('groove',      [3, 4] * 4,                    'apbkhrs'),
    ('dies irae',   [5, 6, 7, 8] * 2,              'Aeqbkhxrs'),
    ('dies irae',   [5, 6, 7, 8] * 2,              'Aeqtbkhxrs'),
    ('breakdown',   [5, 6, 7, 8, 9, 10],           'acpe'),
    ('build',       list(range(31, 39)),           'acp'),
    ('drop 1',      list(range(1, 9)),             'mgAelbkhoxrs'),
    ('drop 1',      list(range(1, 9)),             'mgAeqLbkhoxrsR'),
    ('respiro',     list(range(21, 29)),           'azbkr'),
    ('breakdown 2', list(range(54, 62)),           'cpe'),
    ('build 2',     list(range(74, 82)),           'cueK'),
    ('build 2',     list(range(82, 89)) + [45],    'acueKh'),
    ('drop 2',      list(range(1, 9)),             'mgAecLbkhoxrsR'),
    ('drop 2',      list(range(46, 54)),           'acpeLbkhoxrsR'),
    ('outro',       [3, 4, 3, 4],                  'apbkhr'),
    ('outro',       [9, 10],                       'ak'),
    ('fim',         [11, 12],                      'mg'),
]
INI, t = [], 0.0
for nome, cs, fl in FORMA:
    INI.append(t); t += len(cs) * COMP
DUR = t + 7.0
def ini_secao(nome, k=0): return [i for (n_, _, _), i in zip(FORMA, INI) if n_ == nome][k]
def fim_secao(nome):
    i = max(j for j, f in enumerate(FORMA) if f[0] == nome); return INI[i] + len(FORMA[i][1]) * COMP
T_DROP1, T_DROP2 = ini_secao('drop 1'), ini_secao('drop 2')
T_BUILD1, T_BUILD2 = ini_secao('build'), ini_secao('build 2')
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); compassos: {sum(len(f[1]) for f in FORMA)}', flush=True)
for (n_, cs, fl), i in zip(FORMA, INI): print(f'  {int(i // 60)}:{i % 60:04.1f} {n_}')

# dinâmica do coro (marcas da partitura): nível vigente em cada compasso
NIVEL = {'ff': 1.0, 'f': 0.85, 'p': 0.55, 'pp': 0.42}
MARCAS = sorted((c + f, v) for c, f, p, v in PT.D['marcas'] if v in NIVEL and p in ('Soprano', 'Bass'))
def din(n):
    v = [NIVEL[x] for c, x in MARCAS if c <= n + 0.5]
    return v[-1] if v else 1.0

# ---------------------------------------------------------------- automação
def curva(pontos, geom=True):
    tt = np.arange(int(DUR * S.SR) + S.SR) / S.SR
    xs, ys = zip(*pontos)
    return (np.exp(np.interp(tt, xs, np.log(ys))) if geom else np.interp(tt, xs, ys)).astype(np.float32)
CORTE_RIFF = curva([(0, 300), (ini_secao('intro'), 300), (ini_secao('groove'), 1100), (ini_secao('dies irae'), 2200),
                    (ini_secao('breakdown'), 1500), (T_BUILD1, 1200), (T_DROP1 - TEMPO, 9000), (T_DROP1, 5000),
                    (ini_secao('respiro'), 1500), (T_BUILD2, 700), (T_DROP2 - TEMPO, 10000), (T_DROP2, 6000),
                    (ini_secao('outro'), 3500), (fim_secao('outro'), 400), (DUR, 400)])
CORTE_PAD = curva([(0, 500), (ini_secao('dies irae'), 1500), (T_BUILD1, 1200), (T_DROP1 - TEMPO, 8000), (T_DROP1, 3500),
                   (ini_secao('breakdown 2'), 900), (T_DROP2 - TEMPO, 9000), (T_DROP2, 4000), (DUR, 1200)])
VOL = curva([(0, 0.95), (ini_secao('intro') - 0.01, 0.95), (ini_secao('intro'), 0.35), (ini_secao('groove'), 1.0),
             (ini_secao('breakdown'), 0.8), (T_DROP1 - 0.01, 0.85), (T_DROP1, 1.0), (ini_secao('breakdown 2'), 0.7),
             (T_DROP2 - 0.01, 0.8), (T_DROP2, 1.0), (fim_secao('outro'), 0.9), (DUR, 0.9)], geom=False)

# ---------------------------------------------------------------- eventos (renderizados uma faixa por vez, depois)
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
BUMBOS = []

def instancias():
    for (sec, cs, fl), t0 in zip(FORMA, INI):
        for i, n in enumerate(cs):
            seguidos = 1                               # quantos compassos seguidos da partitura vêm a partir deste
            while i + seguidos < len(cs) and cs[i + seguidos] == n + seguidos: seguidos += 1
            yield sec, fl, n, t0 + i * COMP, i, len(cs), seguidos * 4

GATE = [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1]
for sec, fl, n, t0, i, tot, lim in instancias():
    drop = sec.startswith('drop')
    corta = lambda tn, d: max(0.05, min(d, lim - tn))   # nota ligada não atravessa um corte da forma
    # escalas -> riff ácido (8ª abaixo); nos drops, a 8ª original por cima, mais baixa
    esc = PT.rapidas(n)
    if not esc and 'A' in fl and not ('m' in fl and PT.martelos(n)): esc = PT.rapidas(3)
    if 'a' in fl or 'A' in fl:
        for k, (tn, d, m) in enumerate(esc):
            ac = abs(tn - round(tn)) < 1e-3
            ev('riff', t0 + tn * TEMPO, S.nota_acid, m - 12, d * TEMPO * 0.85, 0.9 if ac else 0.7, ac, pan=0.25 if k % 2 else -0.25)
            if drop: ev('riff', t0 + tn * TEMPO, S.nota_acid, m, d * TEMPO * 0.8, 0.3, False, 1400, pan=-0.5 if k % 2 else 0.5)
    if 'm' in fl:
        for tn, ms in PT.martelos(n):
            ev('martelo', t0 + tn * TEMPO, S.nota_martelo, ms, 1.0 if max(ms) > 60 else 0.8, TEMPO * 0.9)
    if 'g' in fl and PT.e_martelo(n):
        for tb in (1, 3): ev('martelo', t0 + tb * TEMPO, S.gran_cassa, 1.0)
    if 'p' in fl:
        for h in (0, 1):
            for m in PT.voicing(PT.HARM[(n, h)][0]):
                ev('pad', t0 + h * 2 * TEMPO, S.nota_pad, m, 2 * TEMPO, 0.45, 0.15 if drop else 0.5, 1.0)
    if 'c' in fl:
        for v, pan, g in (('Soprano', 0.12, 1.0), ('Alto', -0.35, 0.8), ('Tenor', 0.35, 0.8), ('Bass', -0.1, 0.9)):
            for c, tn, d, m in PT.CORO[v]:
                if c == n: ev('coro', t0 + tn * TEMPO, S.nota_coro, m, corta(tn, d) * TEMPO * 0.97, g * din(n), pan=pan)
    if 'q' in fl or 'z' in fl:
        for h in (0, 1):
            for j, m in enumerate(PT.voicing(PT.HARM[(n, h)][0], 60)):
                ev('coroq', t0 + h * 2 * TEMPO, 'z' if 'z' in fl else 'q', m, h, pan=(j - 1) * 0.45)
    if 'e' in fl:
        for k, (tn, d, m) in enumerate(PT.tremulos(n)):
            ev('arco', t0 + tn * TEMPO, S.nota_arco, m, corta(tn, d) * TEMPO * 0.92, 0.35, pan=0.3 if m >= 60 else -0.3)
    if 't' in fl and i >= tot // 2:
        for c, tn, d, m in PT.TEMA:
            if c == n: ev('pluck', t0 + tn * TEMPO, S.nota_pluck, m, 0.7, 0.3, pan=0.1)
    if 'u' in fl:
        for c, tn, d, ms, l, ex in PT.P['Piano D']:
            if c == n:
                for m in ms: ev('pluck', t0 + tn * TEMPO, S.nota_pluck, m, 0.6, 0.28, pan=0.3 if m >= 65 else -0.3)
    if 'l' in fl or 'L' in fl:
        for c, tn, d, m in PT.TEMA:
            if c == n:
                ev('lead', t0 + tn * TEMPO, S.nota_lead, m, corta(tn, d) * TEMPO * 0.95, 0.55)
                if 'L' in fl: ev('lead', t0 + tn * TEMPO, S.nota_lead, m + 12, corta(tn, d) * TEMPO * 0.95, 0.33)
    if 'b' in fl:
        for h in (0, 1):
            m = 36 + PT.HARM[(n, h)][1] % 12
            m = m - 12 if m > 43 else m                 # Sol 1 .. Fá# 2: o grave do hard techno
            for bt in range(2):
                for s16 in (1, 2, 3):
                    ev('baixo', t0 + (h * 2 + bt + s16 / 4) * TEMPO, S.nota_baixo, m + 12, TEMPO / 4 * 0.85, 0.95 if s16 != 2 else 0.75)
    for bt in range(4):
        tb = t0 + bt * TEMPO
        if 'k' in fl or 'K' in fl:
            v = 1.0 if 'k' in fl else 0.35 + 0.4 * i / tot
            ev('bumbo', tb, S.bumbo_duro, v); BUMBOS.append(tb)
            if 'r' in fl: ev('rumble', tb, S.bumbo_duro, v)
        if 'h' in fl and 'o' not in fl: ev('perc', tb + TEMPO / 2, S.chimbal, False, 0.4, pan=0.25)
        if 'o' in fl: ev('perc', tb + TEMPO / 2, S.chimbal, True, 0.26, pan=-0.15)
        if 's' in fl:
            for s16, v in ((1, 0.09), (3, 0.13)): ev('perc', tb + s16 * TEMPO / 4, S.chimbal, False, v, pan=-0.4)
        if 'x' in fl and bt % 2 == 1: ev('perc', tb, S.palma, 0.6)
        if 'R' in fl: ev('perc', tb, S.chimbal, True, 0.08, pan=0.5)

# builds, drops, transições
def rufo(t0, t1, ganho=0.5):
    tb = t0
    while tb < t1 - 0.01:
        fr = (tb - t0) / (t1 - t0)
        ev('perc', tb, S.caixa, 0.1 + ganho * fr ** 1.6)
        tb += TEMPO / (1 if fr < 0.25 else 2 if fr < 0.5 else 4 if fr < 0.8 else 8)
for tb0, tb1 in ((T_BUILD1, T_DROP1 - TEMPO), (T_DROP2 - 4 * COMP, T_DROP2 - TEMPO)):
    rufo(tb0, tb1, 0.45)
for tb0, tb1 in ((T_BUILD1, T_DROP1 - TEMPO), (T_DROP2 - 8 * COMP, T_DROP2 - TEMPO)):
    ev('fx', tb0, S.subida, tb1 - tb0, 0.18)
for t_ in (T_DROP1, T_DROP2, 0.0):
    ev('fx', t_, S.impacto, 0.8); ev('fx', t_, S.prato, 0.55)
for nome in ('groove', 'dies irae', 'respiro', 'outro'):
    ev('fx', ini_secao(nome), S.prato, 0.35)
ev('fx', ini_secao('fim'), S.impacto, 0.7)
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- render + mix, uma faixa por vez (a máquina tem 7 GB)
NA = int(DUR * S.SR) + S.SR
def coroq(m, h, modo):
    nota = S.nota_coro(m, 2 * TEMPO, 0.6)
    if modo == 'z':                                     # picota em semicolcheias
        idx = (np.arange(len(nota)) / S.SR / (TEMPO / 4)).astype(int)
        nota = nota * S.lp(np.array(GATE)[(idx + h * 8) % 16].astype(float), 120)
    return nota
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        s = coroq(args[0], args[1], fn) if nome == 'coroq' else fn(*args)
        S.somar(x, s.astype(np.float32), t0, pan, g)
    return x
def norm(x, ref_db):
    q = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + q] ** 2) for i in range(0, len(x), q)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return (x * (10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12))).astype(np.float32)
SILENCIO = np.ones(NA, dtype=np.float32)               # 1 tempo de silêncio antes de cada drop
for t_ in (T_DROP1, T_DROP2):
    i0, i1 = int((t_ - TEMPO) * S.SR), int(t_ * S.SR)
    SILENCIO[i0:i0 + 400] = np.linspace(1, 0, 400); SILENCIO[i0 + 400:i1] = 0
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = norm(np.asarray(x, dtype=np.float32) * SILENCIO[:, None], ref_db); mix += x
    if rev: envio += rev * x
SC = lambda x, p=0.6, s=0.18: S.sidechain(x, BUMBOS, p, s)
print('faixas…', flush=True)
entra(SC(S.delay_pingpong(S.lp_var(S.hp(render('riff'), 120), CORTE_RIFF, q=1.5), TEMPO * 3 / 4, 0.3, corte=3000), 0.5), -21, 0.3)
entra(SC(S.lp_var(render('pad'), CORTE_PAD, q=1.0), 0.75), -24, 0.6)
entra(S.hp(S.formante_aah(render('coro')), 140), -19, 1.0)
entra(SC(S.hp(S.formante_aah(render('coroq')), 160), 0.55), -24, 0.7)
entra(SC(S.hp(render('arco'), 180), 0.4), -25, 0.5)
entra(S.delay_pingpong(S.hp(render('pluck'), 250), TEMPO * 3 / 4, 0.35), -25, 0.5)
entra(SC(S.hp(render('lead'), 300), 0.45), -20, 0.35)
entra(SC(S.lp(render('baixo'), 2500), 0.85, 0.12), -19)
entra(SC(np.tanh(3 * S.lp(S.reverb(render('rumble') * 0.6, seg=2.0, escuro=400), 120)) * 0.35, 0.95, 0.15), -27)
entra(render('bumbo'), -16)
entra(render('martelo'), -16, 0.6)
entra(render('perc'), -25)
entra(render('fx'), -26)
print('catedral…', flush=True)
entra(S.reverb(envio, seg=5.0, escuro=5000) * (0.15 + 0.85 * SILENCIO[:, None]), -20); del envio
mix *= VOL[:len(mix), None]
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
# curva de energia por seção (pra conferir: drop > build, silêncio < −30 dB)
for (n_, cs, fl), i in zip(FORMA, INI):
    a, b = int(i * S.SR), int((i + len(cs) * COMP - TEMPO) * S.SR)
    print(f'  {n_:12s} {10 * np.log10(np.mean(mix[a:b] ** 2) + 1e-12):6.1f} dB')
for t_ in (T_DROP1, T_DROP2):
    seg = mix[int((t_ - TEMPO * 0.8) * S.SR):int(t_ * S.SR)]
    print(f'  silêncio    {10 * np.log10(np.mean(seg ** 2) + 1e-12):6.1f} dB')
