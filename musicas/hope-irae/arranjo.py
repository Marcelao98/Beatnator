"""HOPE × DIES IRAE — a batalha: o "Hope" (dai, Umineko) em UPLIFTING TRANCE contra o Dies irae do Mozart (Requiem
K. 626) CLÁSSICO, na gravação do Abbado (Berliner Philharmoniker + Coro da Rádio Sueca, Salzburgo, 1999). Modelo de
forma: "Libera Me From Hell" (Gurren Lagann) — cada lado se apresenta sozinho, os rounds se revezam, há um degrau pra
trás no meio e o trecho final, longo, tem os dois juntos. Aqui a esperança ganha: o Hope é Fá maior e o Dies irae é
Ré menor, a mesma escala com outro chão; o fim é a caixinha de música e um Fá maior.
Regras: o Mozart é sempre a GRAVAÇÃO (coro + orquestra), nunca esticada nem afinada; quando ela toca, a grade é a do
maestro (../dies-irae-mozart/dados/batidas.json, ~144 bpm) e a harmonia é a dele. Quando o Hope manda, a harmonia é a
do Hope e o coro entra só em PEDAÇOS escolhidos pela partitura: sílabas cujas notas cabem no acorde do Hope (FRAG).
Linha do tempo (R = batida da gravação; c. = compasso do Hope):
  caixa   a caixinha do Hope sozinha (c. 1–8, 138)            → moz1   Mozart puro, R 0–76 ("Dies irae… cuncta stricte")
  hope1   Hope puro em trance (gancho + tema A, 144)          → round1 R 84–156: o coro e a orquestra inteiros, só um
  bumbo abafado no fundo (MOZART VENCE) → round2 R 156–208: os baixos perguntam "Quantus tremor" e quem responde é o
  lead + a caixinha do Hope, com a bateria do trance (empate) → silêncio com o "cunc-" → drop1 refrão c. 28–43 (146)
  com o coro em pedaços (HOPE NA FRENTE) → virada R 0–32: o Dies irae inteiro de novo, a pista some, a caixinha
  apanhando (MOZART VENCE) → ponte c. 44–51 → build c. 52–59 com os golpes do coro → silêncio → drop2 c. 60–98 (148,
  refrão ff + clímax + a última volta, ~63 s) com o coro junto o tempo todo → fim: o último "Dies irae" de longe, a
  caixinha responde (c. 1–4) e um Fá maior.
v2 (07/12/2026) — ele achou a v1 "colada": as trocas eram súbitas, os dois lados não se mesclavam. O que mudou:
  · PONTES: toda entrada do Mozart vem de um coro ao contrário (a própria gravação invertida, crescendo até o ataque) e
    a pista não some: é afogada (bumbo e arpejo seguem o maestro e o filtro fecha em 8–16 batidas). A gravação não é
    mais cortada em R 76: o interlúdio da orquestra (R 76–84) toca inteiro com a pista subindo por baixo, e o Hope
    entra no compasso de Lá menor do gancho (c. 5), que é pra onde o Mi maior do interlúdio resolve.
  · ANDAMENTO: cada trecho do Hope começa e acaba no andamento da borda da gravação (rampas), em vez de saltar.
  · MATERIAL TROCADO: a caixinha dobra o soprano do Mozart (moz1, round 1, o coro de longe na ponte); nos drops, cordas,
    tímpano e gran cassa (e coro "aah" no drop 2) tocam os acordes do Hope.
  · UM FIO: um pulso de cordas em colcheias do Mozart puro até o fim do drop 2, na harmonia de quem manda.
  · A MESMA SALA: gravação e sintes mandam pro mesmo reverb; os pedaços do coro perdem o grave (220 Hz).
  · TEMPO TRAVADO SEM ESTICAR: cada sílaba do coro continua colada no seu tempo e agora é aparada no tamanho da vaga
    (não invade a seguinte). Nada é esticado nem afinado.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; HOPE = AQUI.parent / 'hope/dados'; MOZ = AQUI.parent / 'dies-irae-mozart/dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
SR = S.SR; RNG = np.random.default_rng(1791 + 11); F32 = np.float32
AFIN = 0.06                                                          # a orquestra do Abbado: ~+6 cents; os sintes vão junto
_mtof = S.mtof
S.mtof = lambda m: _mtof(np.asarray(m, dtype=float) + AFIN)
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(tri, lo=57): return sorted(em(p, lo) for p in tri)

# ---------------------------------------------------------------- o Hope (a leitura da A Beat of Hope)
P = {p['nome']: p['notas'] for p in json.load(open(HOPE / 'notas.json'))['pautas']}
def eventos(nome): return sorted((((n - 1) * 4 + t, d, ms, liga) for n, t, d, ms, liga, ex in P[nome]), key=lambda e: e[:2])
def mono(nome):
    por = defaultdict(list)
    for e in eventos(nome): por[round(e[0], 4)].append(e)
    linha = []
    for b in sorted(por):
        m = max(x for e in por[b] for x in e[2]); es = [e for e in por[b] if m in e[2]]
        d = max(e[1] for e in es); liga = any(e[3] for e in es)
        if linha and linha[-1][3] and linha[-1][2] == m and abs(linha[-1][0] + linha[-1][1] - b) < 1e-3:
            linha[-1] = (linha[-1][0], linha[-1][1] + d, m, liga); continue
        linha.append((b, d, m, liga))
    return [(a[0], min(a[1], p[0] - a[0]), a[2]) for a, p in zip(linha, linha[1:])] + [linha[-1][:3]]
def todas(nome, pedal=0.0):
    out = []; aberta = {}
    for b, d, ms, liga in eventos(nome):
        for m in ms:
            k = aberta.get(m)
            if k is not None and abs(out[k][0] + out[k][1] - b) < 1e-3: out[k] = (out[k][0], out[k][1] + d, m)
            else: out.append((b, d, m)); k = len(out) - 1
            if liga: aberta[m] = k
            else: aberta.pop(m, None)
    return [(b, max(d, pedal), m) for b, d, m in out]
MEL = mono('Piano D')
PIANO = todas('Piano D') + todas('Piano E', pedal=1.0)
ESCALA = {5: (5, 9, 0), 7: (7, 10, 2), 9: (9, 0, 4), 10: (10, 2, 5), 0: (0, 4, 7), 2: (2, 5, 9), 4: (4, 7, 10)}   # Fá maior
def acorde_meio(n, h):
    b0 = (n - 1) * 4 + 2 * h
    graves = [(b, m) for b, d, ms, l in eventos('Piano E') for m in ms if b <= b0 + 1e-6 and b + max(d, 2) > b0 - 1e-6 and b >= b0 - 2]
    if not graves: return None
    r = min(m for b, m in graves if b == max(bb for bb, mm in graves)) % 12
    soa = {m % 12 for nome in P for b, d, ms, l in eventos(nome) for m in ms if b0 <= b < b0 + 2}
    tri = ESCALA.get(r, (r, (r + 4) % 12, (r + 7) % 12))
    if (r + 4) % 12 in soa and (r + 3) % 12 not in soa: tri = (r, (r + 4) % 12, (r + 7) % 12)
    return tri
def grave(n, h):
    b0 = (n - 1) * 4 + 2 * h
    ms = [m for b, d, mm, l in eventos('Piano E') for m in mm if abs(b - b0) < 1e-6]
    return min(ms) if ms else None
ACH = {}
for n in range(1, 99):
    for h in (0, 1):
        g0, g1 = grave(n, 0), grave(n, 1)
        arpejo = h == 1 and g0 is not None and (g1 is None or g1 > g0 + 5)
        ACH[n, h] = (ACH[n, 0] if arpejo else acorde_meio(n, h)) or ACH.get((n, 0) if h else (n - 1, 1))
ACH[51, 0] = ACH[51, 1] = (2, 6, 9)
INTRO_CH = [(2, 5, 9), (10, 2, 5), (5, 9, 0), (0, 4, 7), (9, 0, 4), (10, 2, 5), (5, 9, 0), (0, 4, 7)]   # Rém Si♭ Fá Dó Lám Si♭ Fá Dó
def ch(n, beat): return ACH[n, int(beat >= 2)]
def caixinha(m, vel=1.0):
    n = int(1.6 * SR); tt = np.arange(n) / SR; f = S.mtof(m)
    s = sum(a * np.sin(2 * np.pi * f * r * tt + RNG.random() * 6) * np.exp(-tt / dec)
            for r, a, dec in ((1, 1.0, 0.55), (2.0, 0.25, 0.25), (3.9, 0.22, 0.08), (6.8, 0.1, 0.035)))
    return s * np.minimum(1, tt / 0.002) * vel
def piano(m, dur, vel=1.0):
    f = float(S.mtof(m)); tau = float(np.clip(2.6 * (261 / f) ** 0.6, 0.35, 6)); rel = 0.18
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

# ---------------------------------------------------------------- o Mozart (a partitura, em batidas R da gravação)
Q = {p['nome']: p['notas'] for p in json.load(open(MOZ / 'notas.json'))['pautas']}
NR = 272
def soando(nome, r):
    return [m for c, pos, d, ms, *_ in Q[nome] for m in ms if (c - 1) * 4 + pos <= r + 1e-6 < (c - 1) * 4 + pos + d - 1e-6]
BASS = []; CLS = []; PCM = []                                        # por batida: baixo, 3 classes do acorde, tudo o que soa
for r in range(NR):
    b = soando('Cb', r) or soando('Vc', r) or soando('B', r)
    BASS.append(min(b) % 12 if b else (BASS[-1] if BASS else 2))
    h = np.zeros(12); a = r - r % 2; soa = set()
    for nome in ('S', 'A', 'T', 'B', 'Vln1', 'Vln2', 'Vla', 'Vc'):
        for c, pos, d, ms, *_ in Q[nome]:
            t0 = (c - 1) * 4 + pos; o = min(t0 + d, a + 2) - max(t0, a)
            if o > 0:
                for m in ms: h[m % 12] += o * (2 if nome in 'SATB' else 1)
            if min(t0 + d, r + 1) - max(t0, r) > 0: soa.update(m % 12 for m in ms)
    CLS.append([int(i) for i in np.argsort(-h)[:3]] if h.max() > 0 else CLS[-1]); PCM.append(soa)
SOP = [((c - 1) * 4 + pos, d, max(ms)) for c, pos, d, ms, *_ in Q['S']]
ATQ_CORO = sorted({(c - 1) * 4 + pos for n in 'SATB' for c, pos, d, ms, lig, *_ in Q[n] if not lig})
# pedaços do coro por acorde do Hope (R inicial, R final): todas as notas cantadas ali são do acorde (ou vizinhas boas)
FRAG = {(2, 5, 9): [(0, 4), (12, 16), (240, 244), (0, 4), (224, 228)],   # Rém: "Di-es i-", "sol-vet", c. 61, c. 57
        (10, 2, 5): [(244, 248)],                                        # Si♭: c. 62 (Ré Si♭ Fá)
        (5, 9, 0): [(36, 40), (40, 44)],                                 # Fá: "Quantus tremor est futurus" (Fá maior puro)
        (0, 4, 7): [(84, 88), (48, 50)],                                 # Dó: c. 22 (Mi Dó Lá = Dó com 6ª), c. 13 (Sol Dó Ré)
        (7, 10, 2): [(198, 200), (148, 150)],                            # Solm
        (9, 0, 4): [(96, 100)]}                                          # Lám

# ---------------------------------------------------------------- a gravação e a linha do tempo
BAT = np.array(json.load(open(MOZ / 'batidas.json'))['lisa'])
def tr(r): return float(np.interp(r, np.arange(len(BAT)), BAT))      # batida da gravação → segundos na gravação
def bpm_r(a, b): return float(60 * (b - a) / (BAT[b] - BAT[a]))     # o andamento do maestro entre duas batidas
FORMA = [('caixa', 32, ((0, 138), (24, 138), (32, 136))), ('moz1', (0, 84)),
         ('hope1', 64, ((0, bpm_r(80, 84)), (8, 144), (56, 144), (64, bpm_r(84, 88)))), ('round1', (84, 156)),
         ('round2', (156, 208)), ('drop1', 64, ((0, 146), (56, 146), (64, 138))), ('virada', (0, 32)),
         ('ponte', 32, ((0, 142), (8, 144), (32, 144))), ('build', 32, ((0, 144), (32, 147))), ('sil', 1, ((0, 147), (1, 147))),
         ('drop2', 156, ((0, 147), (156, 147))), ('fim', 24, ((0, 138), (24, 138)))]
TB = [0.0]; SEC = []; RS = []; SECOES = []
for nome, a, *bpm in FORMA:
    k0 = len(SEC)
    if bpm:
        xs, ys = zip(*bpm[0])
        for i in range(a): SEC.append(nome); RS.append(i); TB.append(TB[-1] + 60 / float(np.interp(i + 0.5, xs, ys)))
    else:
        for r in range(*a): SEC.append(nome); RS.append(r); TB.append(TB[-1] + BAT[r + 1] - BAT[r])
    SECOES.append((nome, k0, len(SEC)))
K_FIM = len(SEC); PER = 60 / 147
TB = np.array(TB + [TB[-1] + (i + 1) * 60 / 138 for i in range(64)])
def tb(k): return float(np.interp(k, np.arange(len(TB)), TB))
def K(nome, ponta=0): return next(a if ponta == 0 else b for n, a, b in SECOES if n == nome)
def kr(nome, r): return K(nome) + r - next(a[0] for n, a, *_ in FORMA if n == nome)   # batida R da seção → batida da faixa
T_FIM = tb(K_FIM); DUR = T_FIM + 9.0
SILS = [(tb(kr('round2', 206)), tb(kr('round2', 208))), (tb(K('sil')), tb(K('sil', 1)))]
def mmss(t): return f'{int(t // 60)}:{t % 60:04.1f}'

# ---------------------------------------------------------------- o coro da gravação (picotes colados inteiros)
CORO, sr_c = sf.read(str(MOZ / 'vocals.wav'), dtype='float32'); assert sr_c == SR
def corte(r0, r1, vel=1.0, pre=0.03, solta=0.04, cabe=None):
    """um pedaço do coro entre as batidas r0 e r1 da gravação, sem mexer no tempo nem na altura (cabe = aparar em s)"""
    i0 = int((tr(r0) - pre) * SR); i1 = int(tr(r1) * SR)
    if cabe: i1 = min(i1, i0 + int((pre + cabe) * SR))
    y = CORO[i0:i1].copy()
    a = int(pre * SR * 0.6); s = min(int(solta * SR), len(y) // 2)
    y[:a] *= np.linspace(0, 1, a, dtype=F32)[:, None]; y[-s:] *= np.linspace(1, 0, s, dtype=F32)[:, None]
    return y * F32(vel)

def reverso(r0, r1, vel=1.0):
    """o coro de R r0..r1 ao contrário, crescendo: a ponte que desemboca no ataque de verdade"""
    y = corte(r0, r1, 1.0, 0.0, 0.01)[::-1].copy(); return y * (np.linspace(0, 1, len(y), dtype=F32) ** 2)[:, None] * F32(vel)

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; GATE_JAN = []
def kick(t, v=1.0, faixa='bumbo', bombeia=True):
    ev(faixa, t, S.bumbo, v)
    if bombeia: KICKS.append(t)
def jan(lista, a, b, k0):
    """notas do Hope dos c. a..b postas a partir da batida k0 da faixa → (t, duração em s, midi)"""
    i0, i1 = (a - 1) * 4, b * 4
    return [(tb(k0 + x - i0), tb(k0 + min(x + d, i1) - i0) - tb(k0 + x - i0), m) for x, d, m in lista if i0 - 1e-6 <= x < i1]
def baixo(k, tri, v=1.0):
    t = tb(k); q = (tb(k + 1) - t) / 4
    for s in (1, 2, 3): ev('baixo', t + s * q, S.nota_baixo, em(tri[0], 34), q * 0.8, v)
def chimbais(k, v, fechado=True, com_ride=False):
    t = tb(k); dt = tb(k + 1) - t
    if fechado:
        for s in range(4): ev('chimbal', t + s * dt / 4, S.chimbal, False, v * (0.9 if s == 2 else 0.45), pan=0.25)
    ev('aberto', t + dt / 2, S.chimbal, True, v, pan=-0.15)
    if com_ride: ev('ride', t, ride, 0.5 * v, pan=0.4); ev('ride', t + dt / 2, ride, 0.35 * v, pan=0.4)
ARP_SEQ = (0, 1, 2, 3, 2, 1, 0, 1)
def arp(k, tri, v, i):
    t = tb(k); q = (tb(k + 1) - t) / 4; vs = voicing(tri, 62); vs = vs + [vs[0] + 12]
    for s in range(4):
        ev('arp', t + s * q, S.nota_pluck, vs[ARP_SEQ[(i * 4 + s) % 8]], v * (1 if s == 0 else 0.75), 0.13, pan=(-0.4, 0.4)[s % 2])
def pad(k, nb, tri, v, ataque=0.4, faixa='pad'):
    t = tb(k); dur = tb(k + nb) - t; vs = [em(tri[0], 45)] + voicing(tri)
    if faixa == 'gate': vs += [vs[-1] + 12]; GATE_JAN.append((t, t + dur))
    for m in vs: ev(faixa, t, S.nota_pad, m, dur * 0.98, v, ataque, 1.2 if faixa == 'pad' else 0.2)
def rufo(k0, nb, v=1.0):
    x = 0.0
    while x < nb - 1e-6:
        fr = x / nb; ev('caixa', tb(k0 + x), S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
        x += 1 if fr < 0.25 else 0.5 if fr < 0.5 else 0.25 if fr < 0.75 else 0.125
    ev('fx', tb(k0), S.subida, tb(k0 + nb) - tb(k0), 0.9 * v)
def caixa_musica(k0, vel, a=1, b=8, oit=0):
    for t, d, m in jan(MEL, a, b, k0): ev('cx', t, caixinha, m - 12 + oit, vel, pan=0.15 * np.sin(m))
def tocar_piano(a, b, k0, vel):
    for t, d, m in jan(PIANO, a, b, k0): ev('piano', t, piano, m, d * 1.02, vel * (0.85 if m < 60 else 1.0), pan=(m - 64) / 60)
def lead(a, b, k0, vel, oit=0, faixa='lead'):
    for t, d, m in jan(MEL, a, b, k0): ev(faixa, t, S.nota_lead, m + oit, max(d * 0.92, 0.1), vel)
def silabas(k0, r0, r1, vel=1.0, faixa='golpe'):
    """o coro de R r0..r1 posto na batida k0: cada sílaba (ataque da partitura) colada no seu tempo da pista"""
    atq = [a for a in ATQ_CORO if r0 - 1e-6 <= a < r1 - 1e-6]
    if not atq or atq[0] > r0 + 1e-6: atq = [r0] + atq
    for a, z in zip(atq, atq[1:] + [r1]):
        ev(faixa, tb(k0 + a - r0) - 0.03, corte, a, z, vel, 0.03, 0.05, tb(k0 + z - r0) - tb(k0 + a - r0) + 0.015)
N_FRAG = defaultdict(int)
def coro_no_acorde(k, tri, vel=1.0):
    """um pedaço do coro que cabe no acorde do Hope (rodízio entre os que servem); devolve se achou"""
    if tri not in FRAG: return False
    r0, r1 = FRAG[tri][N_FRAG[tri] % len(FRAG[tri])]; N_FRAG[tri] += 1
    silabas(k, r0, r1, vel); return True
def bateria_drop(k0, a, b, intens=1.0, com_ride=False):
    for i in range((b - a + 1) * 4):
        k = k0 + i; n = a + i // 4; tri = ch(n, i % 4)
        kick(tb(k)); baixo(k, tri, intens); chimbais(k, 0.7 * intens, com_ride=com_ride)
        if i % 2: ev('palma', tb(k), S.palma, 0.9)
        arp(k, tri, 0.55 * intens, i)
        if i % 2 == 0: pad(k, 2, tri, 0.8 * intens, 0.01, 'gate')
        if i % 32 == 0: ev('pratos', tb(k), S.prato, 0.7 if i == 0 else 0.45)
def coro_drop(k0, a, b, barras=None, vel=1.0):
    """nos compassos do drop com um acorde só, o coro canta o pedaço que cabe (barras = quais; None = todos)"""
    for n in range(a, b + 1):
        if (barras is None or n - a in barras) and ACH[n, 0] == ACH[n, 1]: coro_no_acorde(k0 + (n - a) * 4, ACH[n, 0], vel)
def ponte_reversa(k, r0, r1, vel=1.0): ev('reverso', tb(k) - (tr(r1) - tr(r0)), reverso, r0, r1, vel)   # acaba na batida k
def orquestra_hope(k0, a, b, coro=False):
    """a orquestra tocando os acordes do Hope: cordas por meio compasso, tímpano em cada compasso, gran cassa de 8 em 8"""
    for n in range(a, b + 1):
        for h in (0, 1):
            tri = ACH[n, h]; k = k0 + (n - a) * 4 + 2 * h; dur = (tb(k + 2) - tb(k)) * 0.97
            for m in voicing(tri, 50): ev('cordas', tb(k), S.nota_arco, m, dur, 0.5)
            if coro:
                for j, m in enumerate(voicing(tri, 64)): ev('coroq', tb(k), S.nota_coro, m, dur, 0.5, pan=(j - 1) * 0.45)
            if h == 0: ev('timp', tb(k), S.timpano, em(tri[0], 41), 0.8)
        if (n - a) % 8 == 0: ev('timp', tb(k0 + (n - a) * 4), S.gran_cassa, 0.9)
def dobra_soprano(nome, r0, r1, vel):
    """a caixinha do Hope canta junto a linha do soprano do Mozart (só as notas de 1 tempo ou mais)"""
    for x, d, m in SOP:
        if r0 <= x < r1 and d >= 1: ev('cx', tb(kr(nome, x)), caixinha, em(m % 12, 79), vel, pan=0.2 * np.sin(m))
HCH = {}                                                             # o acorde do Hope em cada batida da faixa (pro fio)
C_CX = [(0, 1500)]; C_ARP = [(0, 3000)]; C_PAD = [(0, 1200)]; C_LF = [(0, 400)]

# 1. a caixinha do Hope, sozinha (c. 1–8)
k0 = K('caixa'); caixa_musica(k0, 0.8)
for i in range(8, 32, 4): pad(k0 + i, 4, INTRO_CH[i // 4], 0.22, 1.0)
C_CX += [(tb(k0 + 16), 6000)]
ponte_reversa(K('moz1'), 0, 4, 1.0); ev('fx', tb(k0 + 24), S.subida, tb(k0 + 32) - tb(k0 + 24), 0.3)

# 2. Mozart: R 0–84, a gravação inteira; a caixinha dobra o soprano; no interlúdio da orquestra (R 76–84) a pista sobe
k0 = K('moz1'); dobra_soprano('moz1', 0, 76, 0.3)
for r in range(76, 84):
    k = kr('moz1', r); fr = (r - 76) / 8
    kick(tb(k), 0.3 + 0.5 * fr, 'bumbof', bombeia=False); arp(k, tuple(CLS[r]), 0.25 + 0.3 * fr, r)
ev('fx', tb(kr('moz1', 76)), S.subida, tb(K('hope1')) - tb(kr('moz1', 76)), 0.7); rufo(kr('moz1', 80), 4, 0.6)
C_ARP += [(tb(kr('moz1', 76)), 400), (tb(K('hope1')) - 0.01, 2500)]

# 3. Hope puro em trance: o gancho da caixinha (c. 1–8) e o tema A (c. 12–19), com a pista inteira
k0 = K('hope1'); caixa_musica(k0, 0.9, 5, 8); caixa_musica(k0 + 16, 0.9, 1, 4); caixa_musica(k0 + 32, 0.5, 12, 19)
lead(12, 19, k0 + 32, 0.85); tocar_piano(12, 19, k0 + 32, 0.55)
for i in range(64):
    k = k0 + i; tri = INTRO_CH[(i // 4 + 4) % 8] if i < 32 else ch(12 + (i - 32) // 4, i % 4)   # Lám Si♭ Fá Dó | Rém…
    HCH[k] = tri; kick(tb(k), 0.95); baixo(k, tri, 0.9); chimbais(k, 0.5, fechado=i >= 16)
    if i % 2: ev('palma', tb(k), S.palma, 0.7)
    arp(k, tri, 0.4 + 0.15 * i / 64, i)
    if i % 4 == 0: pad(k, 4, tri, 0.45, 0.2)
for i, v in ((0, 0.9), (32, 0.7)): ev('pratos', tb(k0 + i), S.prato, v)
ev('fx', tb(k0), S.impacto, 0.7); ponte_reversa(K('round1'), 84, 88, 1.0); rufo(k0 + 56, 8, 0.6)
C_ARP += [(tb(k0), 2500), (tb(k0 + 64), 6000)]; C_PAD += [(tb(k0), 3000), (tb(k0 + 64), 6000)]; C_LF += [(tb(k0), 5000)]

# 4. round 1 — MOZART VENCE: R 84–156, o coro e a orquestra inteiros; da pista só um bumbo abafado no fundo
k0 = K('round1'); ev('fim', tb(k0), S.gran_cassa, 1.0)
for i in range(K('round1', 1) - k0):
    k = k0 + i; r = 84 + i
    if i < 8: kick(tb(k), 0.9 - 0.5 * i / 8)                          # a pista não some: é afogada em 16 batidas
    else: kick(tb(k), 0.35 + 0.2 * i / 72, 'bumbof', bombeia=False)
    if i < 16:
        arp(k, tuple(CLS[r]), 0.5 * (1 - i / 16), i)
        if i % 2 == 0: pad(k, 2, tuple(CLS[r]), 0.45 * (1 - i / 16), 0.2)
C_ARP += [(tb(k0), 6000), (tb(k0 + 16), 300)]; C_PAD += [(tb(k0), 6000), (tb(k0 + 16), 400)]
dobra_soprano('round1', 84, 156, 0.28)

# 5. round 2 — EMPATE: os baixos perguntam (R 158, 174, 190: só o bumbo abafado); nas respostas (R 166, 182, 198) o
#    lead e a caixinha do Hope cantam a linha do soprano, com a bateria do trance por baixo da gravação
RESP = ((166, 174), (182, 190), (198, 206))
for r in range(156, 206):
    k = kr('round2', r); t = tb(k); j = r % 4
    if any(a <= r < b for a, b in RESP):
        kick(t, 1.0); ev('aberto', t + (tb(k + 1) - t) / 2, S.chimbal, True, 0.5, pan=-0.15)
        if j % 2: ev('palma', t, S.palma, 0.85)
        q = (tb(k + 1) - t) / 4
        for s in (1, 2, 3): ev('baixo', t + s * q, S.nota_baixo, em(BASS[r], 33), q * 0.8, 0.9)
        if r % 2 == 0: pad(k, 2, tuple(CLS[r]), 0.8, 0.01, 'gate')
        if r >= 204: kick(t + (tb(k + 1) - t) / 2, 0.9)
    else: kick(t, 0.5, 'bumbof', bombeia=False)
for x, d, m in SOP:
    if any(a <= x < b for a, b in RESP):
        k = kr('round2', x); t = tb(k); dur = (tb(k + d) - t) * 0.92
        ev('lead', t, S.nota_lead, m + 12, dur, 1.0); ev('lead', t, S.nota_lead, m, dur, 0.5)
        ev('cx', t, caixinha, m + 12, 0.8, pan=0.2)
for a, b in RESP: ev('pratos', tb(kr('round2', a)), S.prato, 0.6); ev('fx', tb(kr('round2', a)), S.impacto, 0.5)
rufo(kr('round2', 198), 8, 0.9)

# 6. DROP 1 — HOPE NA FRENTE: o refrão (c. 28–43) em trance; o coro em pedaços que cabem no acorde
k0 = K('drop1'); lead(28, 43, k0, 1.0); lead(28, 43, k0, 0.35, oit=-12)
bateria_drop(k0, 28, 43, 1.0); coro_drop(k0, 28, 43, barras=(0, 2, 4, 7, 8, 10, 14)); orquestra_hope(k0, 28, 43)
ev('fx', tb(k0), S.impacto, 1.0); ponte_reversa(K('virada'), 0, 4, 1.0); rufo(k0 + 56, 8, 0.6)
C_ARP += [(tb(k0), 7000), (tb(k0 + 64), 7000)]

# 7. a virada — MOZART VENCE DE NOVO: R 0–32 inteiro; a pista some e a caixinha tenta o gancho, apanhando (só as notas
#    que não batem de frente com o que a orquestra toca, cada vez mais fracas)
k0 = K('virada'); ev('fim', tb(k0), S.gran_cassa, 1.0)
for i in range(8):
    k = k0 + i
    if i < 4: kick(tb(k), 0.8 - 0.5 * i / 4)
    else: kick(tb(k), 0.3, 'bumbof', bombeia=False)
    arp(k, tuple(CLS[i]), 0.45 * (1 - i / 8), i)
    if i % 2 == 0: pad(k, 2, tuple(CLS[i]), 0.4 * (1 - i / 8), 0.2)
C_ARP += [(tb(k0), 6000), (tb(k0 + 8), 300)]; C_PAD += [(tb(k0), 6000), (tb(k0 + 8), 400)]
for x, d, m in MEL:
    if x >= 28: break
    p = (m - 12) % 12; soa = PCM[int(x)]
    if p in soa or not ({(p + 1) % 12, (p - 1) % 12} & soa):
        ev('cx', tb(k0 + x), caixinha, m - 12, 0.75 * (1 - x / 30), pan=0.15 * np.sin(m))

# 8. a ponte (c. 44–51): piano, cordas e pad; o coro lá longe
k0 = K('ponte'); tocar_piano(44, 51, k0, 0.75)
for n in range(44, 52):
    for h in (0, 1):
        tri = ACH[n, h]; k = k0 + (n - 44) * 4 + 2 * h; pad(k, 2, tri, 0.4, 0.8)
        for m in voicing(tri, 50): ev('cordas', tb(k), S.nota_arco, m, (tb(k + 2) - tb(k)) * 0.98, 0.55)
ev('longe', tb(k0 + 8) - 0.05, corte, 0, 6.6, 1.0, 0.05, 0.3); ev('longe', tb(k0 + 24) - 0.05, corte, 0, 4, 0.8, 0.05, 0.3)
for kk, rmax in ((k0 + 8, 6.6), (k0 + 24, 4)):                        # e a caixinha canta essas mesmas notas, junto
    for x, d, m in SOP:
        if x < rmax: ev('cx', tb(kk) + tr(x) - tr(0), caixinha, em(m % 12, 79), 0.4, pan=0.2)
ev('fx', tb(k0), S.impacto, 0.4); ev('pratos', tb(k0), S.prato, 0.4)
C_PAD += [(tb(k0), 2000)]

# 9. o build (c. 52–59): o Hope se levanta; os golpes do coro tentam segurar (nos acordes em que cabem)
k0 = K('build'); tocar_piano(52, 59, k0, 0.65); lead(52, 59, k0, 0.7, faixa='leadf')
for i in range(32):
    k = k0 + i; tri = ch(52 + i // 4, i % 4)
    arp(k, tri, 0.5 + 0.4 * i / 32, i)
    if i >= 8: kick(tb(k), 0.5 + 0.5 * (i - 8) / 24, 'bumbof')
    if i % 2 == 0: pad(k, 2, tri, 0.35, 0.3)
for n, v in ((52, 0.8), (55, 0.9), (56, 0.9), (59, 1.0)): coro_no_acorde(k0 + (n - 52) * 4, ACH[n, 0], v)
rufo(k0 + 8, 24, 0.8)
C_ARP += [(tb(k0), 1000), (tb(k0 + 32), 10000)]; C_PAD += [(tb(k0), 2000), (tb(k0 + 32), 9000)]; C_LF += [(tb(k0), 500), (tb(k0 + 32), 9000)]

# 10. DROP 2, o longo — OS DOIS NO MÁXIMO, O HOPE MANDANDO: refrão ff (c. 60–74), clímax (c. 75–83) e a última volta
#     (c. 84–98), sem cair; o coro canta em todo compasso em que cabe
k0 = K('drop2'); k1 = k0 + 60; k2 = k1 + 36
lead(60, 74, k0, 1.0); lead(60, 74, k0, 0.45, oit=-12)
lead(75, 83, k1, 1.0); lead(75, 83, k1, 0.5, oit=-12)
for t, d, m in jan(MEL, 75, 83, k1): ev('cx', t, caixinha, m, 0.55, pan=0.3)
lead(84, 98, k2, 1.0); lead(84, 98, k2, 0.45, oit=-12); tocar_piano(84, 98, k2, 0.5)
for t, d, m in jan(MEL, 84, 98, k2): ev('cx', t, caixinha, m, 0.5, pan=-0.3)
bateria_drop(k0, 60, 98, 1.0, com_ride=True); coro_drop(k0, 60, 98); orquestra_hope(k0, 60, 98, coro=True)
for k, v in ((k0, 1.0), (k1, 0.9), (k2, 0.9)): ev('fx', tb(k), S.impacto, v); ev('pratos', tb(k), S.prato, 0.9)
C_ARP += [(tb(k0), 9000), (tb(k0 + 156), 9000)]

# 11. o fim: o último "Dies irae" do coro, de longe; a caixinha responde (c. 1–4) e fecha num Fá maior
k0 = K('fim'); ev('fx', tb(k0), S.impacto, 0.8); ev('pratos', tb(k0), S.prato, 0.8)
ev('final', tb(k0 + 1) - 0.08, corte, 0, 6.6, 1.0, 0.08, 0.5)
caixa_musica(k0 + 8, 0.75, 1, 4)
for i in range(4): pad(k0 + 8 + 4 * i, 4, INTRO_CH[i], 0.25, 1.0)
for m in (41, 53, 60, 65, 69, 72, 77): ev('fim', T_FIM, S.nota_pad, m, 4.5, 0.6, 0.3, 4.0)
for m, v in ((77, 0.7), (81, 0.5), (84, 0.5), (89, 0.35)): ev('cx', T_FIM, caixinha, m, v)
# 12. o fio: um pulso de cordas em colcheias do Mozart puro ao fim do drop 2, na harmonia de quem manda no trecho
for nome, c0 in (('drop1', 28), ('ponte', 44), ('build', 52), ('drop2', 60)):
    for i in range(K(nome, 1) - K(nome)): HCH[K(nome) + i] = ch(c0 + i // 4, i % 4)
for k in range(K('moz1') + 8, K('fim')):
    t = tb(k); dt = tb(k + 1) - t
    if SEC[k] == 'sil' or any(a - 1e-6 <= t < b - 1e-6 for a, b in SILS): continue
    vs = voicing(HCH[k] if k in HCH else tuple(CLS[RS[k]]), 60)
    for q in (0, 1): ev('pulso', t + q * dt / 2, S.nota_arco, vs[(2 * k + q) % 3], dt / 2 * 0.7, 0.7 if q == 0 else 0.5, pan=(-0.3, 0.3)[q])
C_CX.append((DUR, 6000)); C_ARP.append((DUR, 3000)); C_PAD.append((DUR, 3000)); C_LF.append((DUR, 3000)); KICKS.sort()
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for n, a, b in SECOES: print(f'  {mmss(tb(a))}  {n:8s} batidas {a}–{b}  (R {RS[a]}–{RS[b - 1] + 1})' if n in ('moz1', 'round1', 'round2', 'virada') else f'  {mmss(tb(a))}  {n:8s} batidas {a}–{b}')
print(f'  {mmss(T_FIM)}  Fá maior')
print('coro nos acordes do Hope:', {('Rém', 'Si♭', 'Fá', 'Dó', 'Solm', 'Lám')[list(FRAG).index(k)]: v for k, v in N_FRAG.items()})
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)
if len(sys.argv) < 2: sys.exit()

# ---------------------------------------------------------------- render
NA = int(DUR * SR) + SR; TT = np.arange(NA) / SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(F32)
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=F32)
GATE = np.ones(NA, dtype=F32)
for k, (a, b) in enumerate(sorted(GATE_JAN)):
    i0, i1 = int(a * SR), int(b * SR); x = (TT[i0:i1] - a) / (b - a) * 8
    GATE[i0:i1] = PADRAO[(x.astype(int) + 8 * (k % 2)) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(F32)
CALA = np.ones(NA, dtype=F32)
for a, b in SILS:
    i0, i1 = int(a * SR), int(b * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
def rampa(niveis):
    p = [(0, niveis[SECOES[0][0]][0])]
    for n, a, b in SECOES: p += [(tb(a) + 0.01, niveis[n][0]), (tb(b) - 0.01, niveis[n][1])]
    p.append((DUR, p[-1][1])); return np.interp(TT, *zip(*p)).astype(F32)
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
GRAV = (('moz1', 0, 84, 0.25, 0.06), ('round1', 84, 208, 0.12, 0.03), ('virada', 0, 32.6, 0.12, 0.4))
def le_grav(x):
    """cola na faixa os três trechos da gravação, 1:1: R 0–84, R 84–208 (rounds 1 e 2) e R 0–32 (a virada)"""
    y = np.zeros((NA, 2), dtype=F32)
    for sec, r0, r1, pre, sai in GRAV:
        i0 = int((tr(r0) - pre) * SR); i1 = int(tr(r1) * SR); s = x[i0:i1].copy()
        a = int(pre * SR * 0.6); z = int(sai * SR)
        s[:a] *= np.linspace(0, 1, a, dtype=F32)[:, None]; s[-z:] *= np.linspace(1, 0, z, dtype=F32)[:, None]
        j = int((tb(K(sec)) - pre) * SR); y[j:j + len(s)] += s
    return y
def sc(x, prof, solta=0.14): return S.sidechain(x, KICKS, prof, solta).astype(F32)

mix = np.zeros((NA, 2), dtype=F32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, cala=True):
    global mix, envio
    x = np.asarray(x, dtype=F32); x = x * F32(ganho_ref(x, ref_db))
    if cala: x *= CALA[:, None]
    mix += x
    if rev: envio += rev * x
# --- o Mozart clássico: coro + orquestra da gravação, com o mesmo ganho (o equilíbrio é o do Abbado)
print('gravação…', flush=True)
voz = le_grav(CORO)
orq, _ = sf.read(str(MOZ / 'orquestra.wav'), dtype='float32'); orq = le_grav(orq)
g = F32(ganho_ref(voz + orq, -13.0))
V_GRAV = rampa({'caixa': (1, 1), 'moz1': (1, 1), 'hope1': (1, 1), 'round1': (1, 1), 'round2': (0.9, 0.9), 'drop1': (1, 1),
                'virada': (1, 1), 'ponte': (1, 1), 'build': (1, 1), 'sil': (1, 1), 'drop2': (1, 1), 'fim': (1, 1)})
voz *= g * V_GRAV[:, None]; orq = sc(orq * g * V_GRAV[:, None], 0.3) * CALA[:, None]
mix += voz; mix += orq; envio += F32(0.3) * (voz + orq); del voz, orq   # a mesma sala dos sintes
print('faixas…', flush=True)
# --- os pedaços do coro (drops, build), o coro de longe e o último "Dies irae"
x = S.pico(S.hp(render('golpe'), 220), 3000, 3.0, 0.8).astype(F32)
nv = np.sqrt(S.lp(np.mean(x ** 2, 1).astype(np.float64), 6).clip(1e-10)); ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
cont = np.clip(np.log10(nv[::441] / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
DUCK_C = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(F32); del nv
def duck(x, prof): return x * (1 - prof * DUCK_C)[:, None]
entra(x, -14.5, 0.7); del x
x = S.hp(render('reverso'), 180); entra(x, -19, 1.2); del x
x = S.lp(S.hp(render('longe'), 300), 1800); entra(x, -26, 2.5); del x
x = S.lp(S.hp(render('final'), 200), 2500); entra(x, -22, 2.0); del x
# --- o Hope
entra(sc(S.delay_pingpong(S.lp_var(render('cx'), curva(C_CX), q=0.8), PER * 3 / 4, 0.4, corte=6000), 0.3), -19, 0.5)
entra(duck(sc(S.delay_pingpong(S.lp_var(S.hp(render('arp'), 200), curva(C_ARP), q=1.4), PER * 3 / 4, 0.35, corte=4000), 0.5), 0.3), -22, 0.35)
entra(sc(S.lp_var(render('pad'), curva(C_PAD), q=0.9), 0.7), -22, 0.5)
entra(duck(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], 0.35), -19, 0.35)
entra(render('piano'), -19, 0.55)
entra(sc(S.hp(render('cordas'), 120), 0.4), -23, 0.6)
entra(sc(S.hp(S.formante_aah(render('coroq')), 200), 0.4), -24, 0.7)
V_PULSO = rampa({'caixa': (0, 0), 'moz1': (0.2, 0.6), 'hope1': (1, 1), 'round1': (0.8, 0.6), 'round2': (0.7, 0.9), 'drop1': (1, 1),
                 'virada': (0.8, 0.6), 'ponte': (0.8, 0.9), 'build': (0.9, 1), 'sil': (1, 1), 'drop2': (1, 1), 'fim': (0, 0)})
entra(sc(S.lp(S.hp(render('pulso'), 250), 5000), 0.4) * V_PULSO[:, None], -25, 0.6)
entra(S.lp(render('timp'), 4000), -22, 0.4)
entra(duck(sc(S.delay_pingpong(S.hp(render('lead'), 250), PER * 3 / 4, 0.3, corte=4500), 0.4), 0.2), -16, 0.45)
entra(sc(S.lp_var(S.hp(render('leadf'), 250), curva(C_LF), q=1.2), 0.3), -20, 0.5)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.1), -18)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 260), -19)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(S.hp(render('ride'), 5000), -30, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -25, 0.2)
entra(S.lp(render('fx'), 9000), -24, 0.2)
x = render('fim'); entra(x, -19, 0.6, cala=False); del x
print('sala…', flush=True)
entra(S.reverb(envio, seg=4.5, escuro=6800, pre=0.03) * CALA[:, None], -18, cala=False); del envio
# o volume geral conta a batalha: o Mozart puro alto mas abaixo dos drops; a ponte lá embaixo; os drops no talo
mix *= rampa({'caixa': (0.6, 0.6), 'moz1': (NIV := float(sys.argv[2]) if len(sys.argv) > 2 else 1.0, NIV), 'hope1': (1, 1),
              'round1': (NIV, NIV), 'round2': (NIV, 1), 'drop1': (1, 1), 'virada': (NIV, NIV), 'ponte': (0.75, 0.8),
              'build': (1, 1), 'sil': (1, 1), 'drop2': (1, 1), 'fim': (1, 1)})[:, None]
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s; pico {np.abs(mix).max():.2f}')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for n, a, b in SECOES: print(f'  {n:8s} {db(tb(a) + 0.02, tb(b) - 0.02):6.1f} dB')
for a, b in SILS: print(f'  silêncio {mmss(a)} {db(a + 0.03, b - 0.02):6.1f} dB')
