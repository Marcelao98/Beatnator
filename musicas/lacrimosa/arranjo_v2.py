"""Lacrimosa – Eclipse v2: a Lacrimosa REPENSADA como faixa de melodic techno (A Beat of Hope).
A v1 tocava a partitura em ordem com batida por baixo; aqui os temas viram matéria-prima e a história é a da pista:
  suspiros (c. 1–2)       -> o riff/loop principal, com o filtro abrindo e fechando ao longo da faixa
  "Lacrimosa dies illa"   -> o tema do drop (c. 3–4 = "Dona eis requiem", c. 22–23)
  "judicandus" (c. 7–8)   -> a subida cromática = o build-up do drop 1
  c. 15–21                -> breakdown 2 ("Huic ergo / Pie Jesu" + o interlúdio dos violinos como build 2)
  Amen (c. 29–30)         -> o fim
Frases de 16 compassos (4/4), elementos entrando e saindo, automação de filtro e volume, 1 tempo de silêncio antes dos
drops, coro "de verdade" só nos breakdowns (no resto: pad e coro picotado).
Tempo: 122 bpm; semínima pontuada do 12/8 = 2 tempos, então 1 compasso da partitura = 2 compassos 4/4.
Uso: python arranjo_v2.py <saida.wav>"""
import json, os, pathlib, sys, wave
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S

BPM = 122.0
TEMPO = 60 / BPM
SPQ = TEMPO * 2 / 1.5                 # semínima da partitura
COMP = 6 * SPQ                        # compasso da partitura = 8 tempos

# ---------------------------------------------------------------- material da partitura (o mesmo da v1)
N = json.load(open(AQUI / 'dados/notas.json')); R = json.load(open(AQUI / 'dados/reducao.json'))
P = {p['nome']: p['notas'] for p in N['pautas']}
RD = {p['nome']: p['notas'] for p in R['pautas']}
def linha_voz(nome):
    out = []
    for n, t, d, ms, liga, ex in sorted(P[nome], key=lambda e: (e[0], e[1])):
        m = max(ms)
        if out and out[-1][4] and out[-1][3] == m and abs(out[-1][0] * 6 + out[-1][1] + out[-1][2] - (n * 6 + t)) < 1e-3:
            out[-1] = (out[-1][0], out[-1][1], out[-1][2] + d, m, liga); continue
        out.append((n, t, d, m, liga))
    return [x[:4] for x in out]
VOZES = {v: linha_voz(v) for v in ('Soprano', 'Alto', 'Tenor', 'Baixo')}
SO_ORQ = {1, 2, 20, 21, 28}
SUSP = sorted([(n, t, d, ms[0]) for n, t, d, ms, v in RD['MD'] if n in SO_ORQ and len(ms) == 1 and d <= 0.5 + 1e-6] +
              [(n, t, d, max(ms) + 12) for n, t, d, ms, v in RD['ME'] if n not in SO_ORQ and abs(t / 1.5 - round(t / 1.5)) > 1e-6])
def soando(n, t):
    pcs = set()
    for v in VOZES.values():
        for n2, t2, d2, m in v:
            if n2 == n and t2 <= t + 1e-6 < t2 + d2: pcs.add(m % 12)
    for nm in ('MD', 'ME'):
        for n2, t2, d2, ms, _ in RD[nm]:
            if n2 == n and t2 <= t + 1e-6 < t2 + max(d2, 0.5): pcs.update(m % 12 for m in ms)
    return pcs
def baixo_em(n, t):
    for n2, t2, d2, m in VOZES['Baixo']:
        if n2 == n and t2 <= t + 1e-6 < t2 + d2: return m
    c = [min(ms) for n2, t2, d2, ms, _ in RD['ME'] if n2 == n and t2 <= t + 1e-6 < t2 + 1.5]
    return min(c) if c else None
ACORDE, BAIXO = {}, {}
for n in range(1, 31):
    for k in range(4):
        pcs = soando(n, k * 1.5 + 0.01)
        ACORDE[(n, k)] = sorted(57 + ((pc - 9) % 12) for pc in pcs)[:4] if pcs else ACORDE.get((n, k - 1) if k else (n - 1, 3), [])
        b = baixo_em(n, k * 1.5 + 0.01)
        BAIXO[(n, k)] = (36 + (b - 36) % 12) if b is not None else BAIXO.get((n, k - 1) if k else (n - 1, 3))

# ---------------------------------------------------------------- a forma (cada linha = um trecho de compassos da partitura)
# elementos: a=riff dos suspiros  p=pad  c=coro cantando (SATB)  q=acordes de coro ("aah" sustentado)  z=coro picotado
#            t=tema num pluck suave  l=tema no supersaw (lead)  L=lead + 8ª acima  b=baixo  k=bumbo  h=chimbal
#            o=chimbal aberto  x=palma  s=shaker  r=rumble  R=ride
FORMA = [
    # seção        compassos da partitura  elementos
    ('intro',     [1, 2, 1, 2],            'ap'),
    ('intro',     [1, 2, 1, 2],            'apr'),
    ('groove',    [1, 2, 1, 2],            'apbkr'),
    ('groove',    [1, 2, 1, 2],            'apbkhrs'),
    ('groove B',  [3, 4, 3, 4],            'apqbkhxrs'),
    ('groove B',  [3, 4, 3, 4],            'apqtbkhxrs'),
    ('breakdown', [3, 4, 5, 6, 7, 8],      'acp'),           # o coro canta; c. 7–8 = build (rufo, riser, filtro)
    ('drop 1',    [3, 4, 3, 4],            'apqlbkhoxrs'),
    ('drop 1',    [3, 4, 3, 4],            'apqLbkhoxrsR'),
    ('respiro',   [1, 2, 1, 2],            'zbkr'),
    ('breakdown 2', [15, 16, 17, 18, 19],  'cp'),
    ('build 2',   [20, 21],                'ap'),
    ('drop 2',    [22, 23, 24, 25],        'acpLbkhoxrsR'),
    ('drop 2',    [22, 23, 24, 25],        'acpLbkhoxrsR'),
    ('outro',     [1, 2, 1, 2],            'apbkhr'),
    ('outro',     [1, 2],                  'apk'),
    ('amen',      [29, 30],                'cp'),
]
INI, t = [], 0.0
for nome, cs, fl in FORMA:
    INI.append(t); t += len(cs) * COMP
DUR = t + 9.0
def ini_secao(nome, k=0): return [i for (n_, _, _), i in zip(FORMA, INI) if n_ == nome][k]
def fim_secao(nome):
    i = max(j for j, f in enumerate(FORMA) if f[0] == nome); return INI[i] + len(FORMA[i][1]) * COMP
T_DROP1, T_DROP2 = ini_secao('drop 1'), ini_secao('drop 2')
T_BUILD1 = ini_secao('breakdown') + 4 * COMP          # c. 7–8 do breakdown
T_BUILD2 = ini_secao('build 2')
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); compassos 4/4: {sum(len(f[1]) for f in FORMA) * 2}', flush=True)
for (n_, cs, fl), i in zip(FORMA, INI): print(f'  {int(i // 60)}:{i % 60:04.1f} {n_}')

# ---------------------------------------------------------------- automação (pontos (s, valor), interpolação geométrica)
def curva(pontos, geom=True):
    tt = np.arange(int(DUR * S.SR) + S.SR) / S.SR
    xs, ys = zip(*pontos)
    return np.exp(np.interp(tt, xs, np.log(ys))) if geom else np.interp(tt, xs, ys)
CORTE_RIFF = curva([(0, 250), (ini_secao('groove'), 900), (ini_secao('groove B'), 1800), (T_BUILD1 - 0.01, 1200),
                    (T_DROP1 - TEMPO, 7000), (T_DROP1, 3500), (ini_secao('respiro'), 600), (T_BUILD2, 500),
                    (T_DROP2 - TEMPO, 8000), (T_DROP2, 4500), (ini_secao('outro'), 3000), (fim_secao('outro'), 250), (DUR, 250)])
CORTE_PAD = curva([(0, 400), (ini_secao('groove B'), 1500), (T_BUILD1, 1200), (T_DROP1 - TEMPO, 8000), (T_DROP1, 3000),
                   (T_BUILD2, 700), (T_DROP2 - TEMPO, 9000), (T_DROP2, 3500), (fim_secao('drop 2'), 2500), (DUR, 900)])
# volume geral: entra do nada, afunda nos breakdowns (sem a batida o mix "respira")
VOL = curva([(0, 0.3), (ini_secao('groove'), 1.0), (ini_secao('breakdown'), 0.8), (T_DROP1 - 0.01, 0.8), (T_DROP1, 1.0), (ini_secao('breakdown 2'), 0.75),
             (T_DROP2 - 0.01, 0.75), (T_DROP2, 1.0), (fim_secao('outro'), 0.85), (DUR, 0.6)], geom=False)

# ---------------------------------------------------------------- notas -> faixas
F = {k: S.faixa(DUR).astype(np.float32) for k in ('riff', 'pad', 'coro', 'coroq', 'tema', 'lead', 'baixo', 'bumbo', 'perc', 'fx')}
BUMBOS = []
def instancias():
    for (sec, cs, fl), t0 in zip(FORMA, INI):
        for i, n in enumerate(cs): yield sec, fl, n, t0 + i * COMP, i, len(cs)

GATE = [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1]   # coro picotado: semicolcheias ligadas/desligadas
for sec, fl, n, t0, i, tot in instancias():
    drop = sec.startswith('drop')
    if 'a' in fl:
        for k, (n2, t2, d2, m) in enumerate(x for x in SUSP if x[0] == n):
            S.somar(F['riff'], S.nota_pluck(m, 0.85, decai=0.18 if drop else 0.24), t0 + t2 * SPQ, 0.35 if k % 2 else -0.35)
            if drop: S.somar(F['riff'], S.nota_pluck(m + 12, 0.35, decai=0.12), t0 + t2 * SPQ + TEMPO * 3 / 4, 0.6 if k % 2 else -0.6)
    if 'p' in fl:
        for k in range(4):
            for m in ACORDE[(n, k)]:
                S.somar(F['pad'], S.nota_pad(m - 12 if not drop else m, 1.5 * SPQ, 0.45, ataque=0.2 if drop else 0.7), t0 + k * 1.5 * SPQ)
    if 'c' in fl:
        for v, pan, g in (('Soprano', 0.12, 1.0), ('Alto', -0.35, 0.8), ('Tenor', 0.35, 0.8), ('Baixo', -0.1, 0.85)):
            for n2, t2, d2, m in VOZES[v]:
                if n2 == n: S.somar(F['coro'], S.nota_coro(m, d2 * SPQ * 0.97, g), t0 + t2 * SPQ, pan)
    if 'q' in fl or 'z' in fl:
        for k in range(4):
            for j, m in enumerate(ACORDE[(n, k)]):
                nota = S.nota_coro(m, 1.5 * SPQ, 0.6)
                if 'z' in fl:                                   # picota em semicolcheias (2 tempos = 8 semicolcheias)
                    st = np.arange(len(nota)) / S.SR
                    idx = (st / (TEMPO / 4)).astype(int)
                    g = np.array(GATE)[(idx + k * 8) % 16].astype(float)
                    g = S.lp(g, 120)                            # bordas macias
                    nota = nota * g
                S.somar(F['coroq'], nota, t0 + k * 1.5 * SPQ, (j - 1.5) * 0.4)
    if 't' in fl and i >= tot // 2:                              # o tema aparece "de leve" na 2ª metade do groove B
        for n2, t2, d2, m in VOZES['Soprano']:
            if n2 == n: S.somar(F['tema'], S.nota_pluck(m, 0.7, decai=0.35), t0 + t2 * SPQ, 0.1)
    if 'l' in fl or 'L' in fl:
        for n2, t2, d2, m in VOZES['Soprano']:
            if n2 == n:
                S.somar(F['lead'], S.nota_lead(m, d2 * SPQ * 0.95, 0.55), t0 + t2 * SPQ)
                if 'L' in fl: S.somar(F['lead'], S.nota_lead(m + 12, d2 * SPQ * 0.95, 0.35), t0 + t2 * SPQ)
    if 'b' in fl:
        for k in range(4):
            m = BAIXO[(n, k)]
            if m is None: continue
            for bt in range(2):
                for s16 in (1, 2, 3):
                    S.somar(F['baixo'], S.nota_baixo(m, TEMPO / 4 * 0.85, 0.9 if s16 != 2 else 0.7), t0 + (k * 2 + bt) * TEMPO + s16 * TEMPO / 4)
    for bt in range(8):
        tb = t0 + bt * TEMPO
        if 'k' in fl: S.somar(F['bumbo'], S.bumbo(1.0), tb); BUMBOS.append(tb)
        if 'h' in fl:
            S.somar(F['perc'], S.chimbal(False, 0.35), tb + TEMPO / 2, 0.25)
        if 's' in fl:
            for s16, v in ((1, 0.08), (3, 0.12)): S.somar(F['perc'], S.chimbal(False, v), tb + s16 * TEMPO / 4, -0.4)
        if 'o' in fl and bt % 2 == 1: S.somar(F['perc'], S.chimbal(True, 0.22), tb + TEMPO / 2, -0.15)
        if 'x' in fl and bt % 2 == 1: S.somar(F['perc'], S.palma(0.55), tb)
        if 'R' in fl: S.somar(F['perc'], S.chimbal(True, 0.07), tb, 0.5)

# ---------------------------------------------------------------- builds, drops, transições
def rufo(t0, t1, ganho=0.7):
    tb = t0
    while tb < t1 - 0.01:
        fr = (tb - t0) / (t1 - t0)
        S.somar(F['perc'], S.caixa(0.1 + ganho * fr ** 1.6), tb)
        tb += TEMPO / (1 if fr < 0.25 else 2 if fr < 0.5 else 4 if fr < 0.8 else 8)
for tb0, tb1 in ((T_BUILD1, T_DROP1 - TEMPO), (T_BUILD2, T_DROP2 - TEMPO)):
    rufo(tb0, tb1, 0.45)
    S.somar(F['fx'], S.subida(tb1 - tb0, 0.18), tb0)          # o riser acaba onde começa o silêncio
for t_ in (T_DROP1, T_DROP2):
    S.somar(F['fx'], S.impacto(0.8), t_); S.somar(F['fx'], S.prato(0.6), t_)
for nome in ('groove', 'groove B', 'respiro', 'outro'):
    S.somar(F['fx'], S.prato(0.35), ini_secao(nome))
S.somar(F['fx'], S.impacto(0.5), ini_secao('amen'))

# ---------------------------------------------------------------- mix (uma faixa por vez: a máquina tem 7 GB)
print('efeitos…', flush=True)
def norm(x, ref_db):
    q = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + q] ** 2) for i in range(0, len(x), q)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return (x * (10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12))).astype(np.float32)
mix = np.zeros_like(F['fx']); envio = np.zeros_like(mix)
def entra(x, ref_db, reverb=0.0):
    global mix, envio
    x = norm(x, ref_db); mix += x
    if reverb: envio += reverb * x
# o silêncio antes do drop: o último tempo do build fica vazio (menos o riser e a reverb, que puxam pro drop)
SILENCIO = np.ones(len(mix), dtype=np.float32)
for t_ in (T_DROP1, T_DROP2):
    i0, i1 = int((t_ - TEMPO) * S.SR), int(t_ * S.SR)
    SILENCIO[i0:i1] = np.linspace(1, 0, 400).tolist() + [0] * (i1 - i0 - 400)
def cala(x): return x * SILENCIO[:len(x), None]

entra(cala(S.sidechain(S.delay_pingpong(S.lp_var(S.hp(F.pop('riff'), 200), CORTE_RIFF, q=1.6), TEMPO * 3 / 4, 0.4, corte=3200), BUMBOS, 0.5)), -22, 0.45)
entra(cala(S.sidechain(S.lp_var(F.pop('pad'), CORTE_PAD, q=1.0), BUMBOS, 0.75)), -23, 0.6)
entra(cala(S.hp(S.formante_aah(F.pop('coro')), 140)), -19, 1.0)
entra(cala(S.sidechain(S.hp(S.formante_aah(F.pop('coroq')), 160), BUMBOS, 0.55)), -24, 0.7)
entra(cala(S.delay_pingpong(S.hp(F.pop('tema'), 300), TEMPO * 3 / 4, 0.35)), -25, 0.5)
entra(cala(S.sidechain(S.hp(F.pop('lead'), 300), BUMBOS, 0.45)), -20, 0.35)
entra(cala(S.sidechain(S.lp(F.pop('baixo'), 2500), BUMBOS, 0.85, 0.12)), -19)
bumbo = F.pop('bumbo')
entra(cala(S.sidechain(np.tanh(3 * S.lp(S.reverb(bumbo * 0.6, seg=2.5, escuro=400), 140)) * 0.35, BUMBOS, 0.95, 0.2)), -27)
entra(cala(bumbo), -17); del bumbo
entra(cala(F.pop('perc')), -26)
entra(cala(F.pop('fx')), -27)
print('catedral…', flush=True)
entra(S.reverb(envio, seg=5.5, escuro=5500) * (0.15 + 0.85 * SILENCIO[:len(envio), None]), -20); del envio   # até a reverb some no silêncio
mix *= VOL[:len(mix), None].astype(np.float32)
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
