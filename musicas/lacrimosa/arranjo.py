"""Lacrimosa (Mozart, K. 626) em melodic techno — A Beat of Hope.
Notas: o coro do PDF do Coro Laudate de Lisboa + a orquestra da redução de TheoA, já lidos e conferidos na Lacrimega
(Retronator) -> dados/notas.json e dados/reducao.json.

Andamento: 122 bpm em 4/4; cada semínima pontuada do 12/8 original vira 2 tempos (meio tempo), então um compasso da
partitura dura 8 tempos (~3,9 s) e as colcheias caem em tercinas sobre o bumbo 4/4.
Uso: python arranjo.py <saida.wav>"""
import json, os, pathlib, sys, wave
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S

BPM = float(os.environ.get('BPM', 122))
TEMPO = 60 / BPM                     # segundos por tempo (batida do bumbo)
SPQ = TEMPO * 2 / 1.5                # segundos por semínima da partitura (semínima pontuada = 2 tempos)
COMP = 6 * SPQ                       # um compasso 12/8 da partitura

# ---------------------------------------------------------------- notas da partitura
N = json.load(open(AQUI / 'dados/notas.json')); R = json.load(open(AQUI / 'dados/reducao.json'))
P = {p['nome']: p['notas'] for p in N['pautas']}
RD = {p['nome']: p['notas'] for p in R['pautas']}

def linha_voz(nome):
    """[(compasso, t, dur, midi)] com ligaduras juntadas"""
    out = []
    for n, t, d, ms, liga, ex in sorted(P[nome], key=lambda e: (e[0], e[1])):
        m = max(ms)
        if out and out[-1][4] and out[-1][3] == m and abs(out[-1][0] * 6 + out[-1][1] + out[-1][2] - (n * 6 + t)) < 1e-3:
            out[-1] = (out[-1][0], out[-1][1], out[-1][2] + d, m, liga); continue
        out.append((n, t, d, m, liga))
    return [x[:4] for x in out]
VOZES = {v: linha_voz(v) for v in ('Soprano', 'Alto', 'Tenor', 'Baixo')}

SO_ORQ = {1, 2, 20, 21, 28}
def suspiros():
    """os suspiros dos violinos (como na Lacrimega): nos compassos só de orquestra a linha de colcheias da mão direita;
    no resto, a 2ª e 3ª colcheia de cada tempo da mão esquerda, uma 8ª acima"""
    out = []
    for n, t, d, ms, v in RD['MD']:
        if n in SO_ORQ and len(ms) == 1 and d <= 0.5 + 1e-6: out.append((n, t, d, ms[0]))
    for n, t, d, ms, v in RD['ME']:
        if n in SO_ORQ: continue
        if abs(t / 1.5 - round(t / 1.5)) > 1e-6: out.append((n, t, d, max(ms) + 12))
    return sorted(out)
SUSP = suspiros()

def soando(n, t):
    """classes de altura soando no compasso n, tempo t (coro + redução)"""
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
    cand = [min(ms) for n2, t2, d2, ms, _ in RD['ME'] if n2 == n and t2 <= t + 1e-6 < t2 + 1.5]
    return min(cand) if cand else None

# acorde e baixo por semínima pontuada (4 por compasso)
ACORDE, BAIXO = {}, {}
for n in range(1, 31):
    for k in range(4):
        pcs = soando(n, k * 1.5 + 0.01)
        ACORDE[(n, k)] = sorted(57 + ((pc - 9) % 12) for pc in pcs)[:4] if pcs else ACORDE.get((n, k - 1) if k else (n - 1, 3), [])
        b = baixo_em(n, k * 1.5 + 0.01)
        BAIXO[(n, k)] = (36 + (b - 36) % 12) if b is not None else BAIXO.get((n, k - 1) if k else (n - 1, 3))

# ---------------------------------------------------------------- forma (seção, compassos, o que toca)
#  c=coro s=suspiros p=pad b=baixo k=bumbo h=chimbal o=chimbal aberto x=palma l=lead r=rumble
FORMA = [
    ('intro',      [1, 2, 1, 2],         'sp'),
    ('entrada',    [1, 2, 1, 2],         'spbkhr'),
    ('lacrimosa',  [3, 4, 5, 6, 7, 8],   'cspbkhxr'),
    ('qua resurget', [9, 10, 11, 12, 13, 14], 'cspbkhoxr'),
    ('pausa',      [15, 16, 17, 18, 19], 'csp'),
    ('subida',     [20, 21],             'sp'),
    ('drop',       [22, 23, 24, 25, 26, 27, 28], 'cspbkhoxlr'),
    ('drop 2',     [3, 4, 5, 6, 7, 8],   'cspbkhoxlr'),
    ('amen',       [29, 30],             'cp'),
]
INI, t = [], 0.0
for nome, cs, fl in FORMA:
    INI.append(t); t += len(cs) * COMP
DUR = t + 8.0
print(f'{DUR:.0f} s; seções', [(f[0], round(i, 1)) for f, i in zip(FORMA, INI)], flush=True)

# ---------------------------------------------------------------- faixas
F = {k: S.faixa(DUR).astype(np.float32) for k in ('coro', 'susp', 'pad', 'baixo', 'bumbo', 'perc', 'lead', 'fx')}
BUMBOS = []

def instancias():
    for (nome, cs, fl), t0 in zip(FORMA, INI):
        for i, n in enumerate(cs):
            yield nome, fl, n, t0 + i * COMP

for sec, fl, n, t0 in instancias():
    forte = sec.startswith('drop')
    if 'c' in fl:
        for v, pan, g in (('Soprano', 0.15, 1.0), ('Alto', -0.35, 0.8), ('Tenor', 0.35, 0.8), ('Baixo', -0.1, 0.85)):
            for n2, t2, d2, m in VOZES[v]:
                if n2 == n: S.somar(F['coro'], S.nota_coro(m, d2 * SPQ * 0.97, g), t0 + t2 * SPQ, pan)
    if 's' in fl:
        for k, (n2, t2, d2, m) in enumerate(x for x in SUSP if x[0] == n):
            S.somar(F['susp'], S.nota_pluck(m, 0.9 if sec in ('intro', 'subida') else 0.75), t0 + t2 * SPQ, 0.3 if k % 2 else -0.3)
    if 'p' in fl:
        for k in range(4):
            for m in ACORDE[(n, k)]:
                S.somar(F['pad'], S.nota_pad(m, 1.5 * SPQ, 0.5 if forte else 0.38, ataque=0.25 if forte else 0.6), t0 + k * 1.5 * SPQ)
    if 'b' in fl:
        for k in range(4):
            m = BAIXO[(n, k)]
            if m is None: continue
            for bt in range(2):                     # 2 tempos por semínima pontuada; baixo nas 3 semicolcheias fora do bumbo
                for s16 in (1, 2, 3):
                    S.somar(F['baixo'], S.nota_baixo(m, TEMPO / 4 * 0.85, 0.9 if s16 != 2 else 0.7), t0 + (k * 2 + bt) * TEMPO + s16 * TEMPO / 4)
    for bt in range(8):                             # 8 tempos por compasso
        tb = t0 + bt * TEMPO
        if 'k' in fl:
            S.somar(F['bumbo'], S.bumbo(1.0), tb); BUMBOS.append(tb)
        if 'h' in fl:
            S.somar(F['perc'], S.chimbal(False, 0.35), tb + TEMPO / 2, 0.25)
            S.somar(F['perc'], S.chimbal(False, 0.12), tb + 3 * TEMPO / 4, -0.25)
        if 'o' in fl and bt % 2 == 1:
            S.somar(F['perc'], S.chimbal(True, 0.22), tb + TEMPO / 2, -0.15)
        if 'x' in fl and bt % 2 == 1:
            S.somar(F['perc'], S.palma(0.55), tb)
    if 'l' in fl:
        for n2, t2, d2, m in VOZES['Soprano']:
            if n2 == n: S.somar(F['lead'], S.nota_lead(m + 12, d2 * SPQ * 0.95, 0.55), t0 + t2 * SPQ)

# ---------------------------------------------------------------- transições
def ini_de(nome): return INI[[f[0] for f in FORMA].index(nome)]
for nome in ('entrada', 'lacrimosa', 'qua resurget', 'drop', 'drop 2'):
    S.somar(F['fx'], S.prato(0.5), ini_de(nome))
# subida: rufo de caixa acelerando + riser, nos 2 compassos de orquestra (c. 20–21)
t0, t1 = ini_de('subida'), ini_de('drop')
tb = t0; k = 0
while tb < t1 - 0.01:
    frac = (tb - t0) / (t1 - t0)
    passo = TEMPO / (1 if frac < 0.25 else 2 if frac < 0.5 else 4 if frac < 0.8 else 8)
    S.somar(F['perc'], S.caixa(0.15 + 0.6 * frac ** 1.5), tb, 0.0)
    tb += passo
S.somar(F['fx'], S.subida(t1 - t0, 0.25), t0)
S.somar(F['fx'], S.impacto(0.8), t1)
S.somar(F['fx'], S.impacto(0.5), ini_de('drop 2'))
S.somar(F['fx'], S.impacto(0.6), ini_de('amen'))

# ---------------------------------------------------------------- processamento por faixa
# uma faixa por vez (a máquina tem 7 GB): processa, normaliza, soma no mix e no envio da reverb, libera
print('efeitos…', flush=True)
def norm(x, ref_db):
    """nível pelo RMS só dos trechos em que a faixa toca (o lead só existe nos drops)"""
    q = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + q] ** 2) for i in range(0, len(x), q)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return (x * (10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12))).astype(np.float32)
mix = np.zeros_like(F['fx'], dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, reverb=0.0):
    global mix, envio
    x = norm(x, ref_db); mix += x
    if reverb: envio += reverb * x

entra(S.sidechain(S.hp(S.formante_aah(F.pop('coro')), 140), BUMBOS, 0.3), -20, 0.9)
entra(S.delay_pingpong(S.hp(F.pop('susp'), 250), TEMPO * 3 / 4, retorno=0.38, corte=3000), -24, 0.5)
fc = np.full(len(mix), 2600.0)                  # na subida o pad abre o filtro (sweep) de 500 Hz até tudo
i0, i1 = int(ini_de('subida') * S.SR), int(ini_de('drop') * S.SR)
fc[i0:i1] = np.geomspace(500, 9000, i1 - i0)
entra(S.sidechain(S.lp_var(F.pop('pad'), fc, q=1.1), BUMBOS, 0.7), -23, 0.6)
entra(S.sidechain(S.lp(F.pop('baixo'), 2500), BUMBOS, 0.85, 0.12), -19)
# rumble: o bumbo num reverb escuro e longo, fechado no grave (marca do melodic techno)
bumbo = F.pop('bumbo')
entra(S.sidechain(np.tanh(3 * S.lp(S.reverb(bumbo * 0.6, seg=2.5, escuro=400), 140)) * 0.35, BUMBOS, 0.95, 0.2), -27)
entra(bumbo, -17); del bumbo
entra(F.pop('perc'), -27)
entra(S.sidechain(S.hp(F.pop('lead'), 300), BUMBOS, 0.45), -24, 0.35)
entra(F.pop('fx'), -28)
print('catedral…', flush=True)
entra(S.reverb(envio, seg=5.0, escuro=5500), -21); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
