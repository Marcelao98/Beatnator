"""A Beat of Hope — "Hope" (dai, Umineko When They Cry) como UPLIFTING TRANCE a 138 bpm.
Dados: dados/notas.json = a leitura conferida do arranjo de piano de Maelstrom (Retronator, A Bit of Hope), 98 c., 4/4.
O Hope já tem a forma do gênero: caixinha de música pp → refrão f → ponte que baixa até o p → refrão ff → clímax 8ª acima.
1 compasso do Hope = 1 compasso da pista (♩ 130 → 138).
  intro: a caixinha (c. 1–8 ×2) com bumbo → groove → breakdown 1: o tema A no piano (c. 12–19) → build: o motivo grave
  (c. 20–27) → silêncio → DROP 1: refrão c. 28–43, lead supersaw → breakdown principal: a ponte c. 44–59 (piano, cordas,
  coro) → silêncio → DROP 2: refrão ff c. 60–74 + clímax c. 75–83 → outro: c. 84–98 a bateria saindo → a caixinha sozinha.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S

D = json.load(open(AQUI / 'dados/notas.json'))
P = {p['nome']: p['notas'] for p in D['pautas']}
BPM = 138; B = 60 / BPM; BAR = 4 * B; SEMI = B / 4

# ---------------------------------------------------------------- leitura: melodia, piano inteiro, harmonia
def eventos(nome): return sorted((((n - 1) * 4 + t, d, ms, liga) for n, t, d, ms, liga, ex in P[nome]), key=lambda e: e[:2])
def mono(nome):
    """a voz de cima, uma nota por vez; ligaduras juntadas; cada nota acaba no máximo onde começa a próxima"""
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
    """todas as notas (b, d, m), ligaduras juntadas; pedal = duração mínima (o 'Con ped.' da mão esquerda)"""
    out = []; aberta = {}
    for b, d, ms, liga in eventos(nome):
        for m in ms:
            k = aberta.get(m)
            if k is not None and abs(out[k][0] + out[k][1] - b) < 1e-3:
                out[k] = (out[k][0], out[k][1] + d, m)
            else: out.append((b, d, m)); k = len(out) - 1
            if liga: aberta[m] = k
            else: aberta.pop(m, None)
    return [(b, max(d, pedal), m) for b, d, m in out]
MEL = mono('Piano D')
PIANO = todas('Piano D') + todas('Piano E', pedal=1.0)
ESCALA = {5: (5, 9, 0), 7: (7, 10, 2), 9: (9, 0, 4), 10: (10, 2, 5), 0: (0, 4, 7), 2: (2, 5, 9), 4: (4, 7, 10)}   # Fá maior
def acorde_meio(n, h):
    """o acorde de cada meio compasso: raiz = o baixo da mão esquerda; tríade diatônica em Fá maior (3ª maior se ela soar)"""
    b0 = (n - 1) * 4 + 2 * h
    graves = [(b, m) for b, d, ms, l in eventos('Piano E') for m in ms if b <= b0 + 1e-6 and b + max(d, 2) > b0 - 1e-6 and b >= b0 - 2]
    if not graves: return None
    r = min(m for b, m in graves if b == max(bb for bb, mm in graves)) % 12
    soando = {m % 12 for nome in P for b, d, ms, l in eventos(nome) for m in ms if b0 <= b < b0 + 2}
    tri = ESCALA.get(r, (r, (r + 4) % 12, (r + 7) % 12))
    if (r + 4) % 12 in soando and (r + 3) % 12 not in soando: tri = (r, (r + 4) % 12, (r + 7) % 12)
    return tri
def grave(n, h):
    """a nota mais grave que a mão esquerda ATACA no tempo 1 (h=0) ou 3 (h=1) do compasso"""
    b0 = (n - 1) * 4 + 2 * h
    ms = [m for b, d, mm, l in eventos('Piano E') for m in mm if abs(b - b0) < 1e-6]
    return min(ms) if ms else None
ACH = {}
for n in range(1, 99):
    for h in (0, 1):
        g0, g1 = grave(n, 0), grave(n, 1)
        arpejo = h == 1 and g0 is not None and (g1 is None or g1 > g0 + 5)   # 2º meio: nota alta = arpejo, não baixo
        ACH[n, h] = (ACH[n, 0] if arpejo else acorde_meio(n, h)) or ACH.get((n, 0) if h else (n - 1, 1))
ACH[51, 0] = ACH[51, 1] = (2, 6, 9)                     # c. 51: Ré com 7ª sobre Lá (o Fá♯ escrito)
INTRO_CH = [(2, 5, 9), (10, 2, 5), (5, 9, 0), (0, 4, 7), (9, 0, 4), (10, 2, 5), (5, 9, 0), (0, 4, 7)]   # Rém Si♭ Fá Dó Lám Si♭ Fá Dó
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(tri, lo=57): return sorted(em(p, lo) for p in tri)

# ---------------------------------------------------------------- instrumentos novos
RNG = np.random.default_rng(11)
def caixinha(m, vel=1.0):
    """caixinha de música: dentes de metal = parciais inarmônicos com decaimento rápido nos agudos"""
    n = int(1.6 * S.SR); tt = np.arange(n) / S.SR; f = S.mtof(m)
    s = sum(a * np.sin(2 * np.pi * f * r * tt + RNG.random() * 6) * np.exp(-tt / dec)
            for r, a, dec in ((1, 1.0, 0.55), (2.0, 0.25, 0.25), (3.9, 0.22, 0.08), (6.8, 0.1, 0.035)))
    return s * np.minimum(1, tt / 0.002) * vel
def piano(m, dur, vel=1.0):
    """piano: harmônicos levemente inarmônicos, decaimento por altura, martelo e duas cordas desafinadas"""
    f = S.mtof(m); tau = float(np.clip(2.6 * (261 / f) ** 0.6, 0.35, 6)); rel = 0.18
    n = int((min(dur, tau * 2.5) + rel) * S.SR); tt = np.arange(n) / S.SR
    s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 12000: break
        amp = (1 / k ** 1.1) * (0.6 + 0.4 * vel)
        s += amp * (np.sin(2 * np.pi * fk * tt) + np.sin(2 * np.pi * fk * 1.0015 * tt)) * np.exp(-tt * k ** 0.6 / tau)
    s += 0.15 * S.lp(RNG.standard_normal(n), 2500) * np.exp(-tt / 0.01)
    env = np.minimum(1, tt / 0.003) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / (rel / 3)))
    return np.tanh(0.6 * s * env) * vel

# ---------------------------------------------------------------- forma
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []; FORMA = []; SIL = []; DROPS = []
C_CX = [(0, 500)]; C_ARP = [(0, 3000)]; C_PAD = [(0, 1200)]; C_LF = [(0, 400)]
cur = 0.0
def secao(nome, barras):
    global cur
    t0 = cur; FORMA.append((nome, t0, t0 + barras * BAR)); cur += barras * BAR; return t0
def silencio():
    global cur
    SIL.append((cur, cur + B)); FORMA.append(('silêncio', cur, cur + B)); cur += B
def janela(lista, a, b, t0):
    """notas (b, d, m) dos c. a..b reposicionadas em t0 (cortadas no fim)"""
    i0, i1 = (a - 1) * 4, b * 4
    return [(t0 + (x - i0) * B, min(d, i1 - x) * B, m) for x, d, m in lista if i0 - 1e-6 <= x < i1]
def ch(n, beat): return ACH[n, int(beat >= 2)]

def bumbo(t, v=1.0): ev('bumbo', t, S.bumbo, v); KICKS.append(t)
def baixo(t, tri, v=1.0):
    r = em(tri[0], 34)
    for s in (1, 2, 3): ev('baixo', t + s * SEMI, S.nota_baixo, r, SEMI * 0.8, v)
def chimbais(t, v, fechado=True, ride=False):
    if fechado:
        for s in range(4): ev('chimbal', t + s * SEMI, S.chimbal, False, v * (0.9 if s == 2 else 0.45), pan=0.25)
    ev('aberto', t + B / 2, S.chimbal, True, v, pan=-0.15)
    if ride: ev('ride', t, S.chimbal, True, 0.5 * v, pan=0.4); ev('ride', t + B / 2, S.chimbal, True, 0.35 * v, pan=0.4)
ARP_SEQ = (0, 1, 2, 3, 2, 1, 0, 1)
def arp(t, tri, v, k):
    vs = voicing(tri, 62); vs = vs + [vs[0] + 12]
    for s in range(4):
        ev('arp', t + s * SEMI, S.nota_pluck, vs[ARP_SEQ[(k * 4 + s) % 8]], v * (1 if s == 0 else 0.75), 0.13, pan=(-0.4, 0.4)[s % 2])
def pad(t, dur, tri, v, ataque=0.4, faixa='pad'):
    vs = [em(tri[0], 45)] + voicing(tri)
    if faixa == 'gate': vs += [vs[-1] + 12]
    for m in vs: ev(faixa, t, S.nota_pad, m, dur, v, ataque, 1.2 if faixa == 'pad' else 0.2)
def rufo(t0, nb, v=1.0):
    k = 0.0
    while k < nb - 1e-6:
        fr = k / nb; ev('caixa', t0 + k * B, S.caixa, v * (0.15 + 0.85 * fr ** 1.4))
        k += 1 if fr < 0.25 else 0.5 if fr < 0.5 else 0.25 if fr < 0.75 else 0.125
    ev('fx', t0, S.subida, nb * B, 0.9 * v)
def caixa_musica(t0, vel, oit=0, faixa='cx'):
    for t, d, m in janela(MEL, 1, 8, t0): ev(faixa, t, caixinha, m - 12 + oit, vel, pan=0.15 * np.sin(m))
def tocar_piano(a, b, t0, vel):
    for t, d, m in janela(PIANO, a, b, t0): ev('piano', t, piano, m, d * 1.02, vel * (0.85 if m < 60 else 1.0), pan=(m - 64) / 60)
def lead(a, b, t0, vel, oit=0, faixa='lead'):
    for t, d, m in janela(MEL, a, b, t0): ev(faixa, t, S.nota_lead, m + oit, max(d * 0.92, SEMI), vel)
def drums_drop(t0, a, b, intens=1.0, palmas=True, ride=False):
    for i in range((b - a + 1) * 4):
        t = t0 + i * B; n = a + i // 4; tri = ch(n, i % 4)
        bumbo(t); baixo(t, tri, intens); chimbais(t, 0.7 * intens, ride=ride)
        if palmas and i % 2: ev('palma', t, S.palma, 0.9)
        arp(t, tri, 0.55 * intens, i)
        if i % 2 == 0: pad(t, 2 * B * 0.97, tri, 0.8 * intens, 0.01, 'gate')
        if i % 32 == 0: ev('pratos', t, S.prato, 0.7 if i == 0 else 0.45)
    DROPS.append((t0, t0 + (b - a + 1) * BAR))

# 1. intro: a caixinha (c. 1–8) ×2 sobre bumbo; o baixo rolante e os chimbais entram no 2º giro
t0 = secao('intro (caixinha)', 16)
for k in range(2): caixa_musica(t0 + k * 8 * BAR, 0.8)
for i in range(64):
    t = t0 + i * B; tri = INTRO_CH[(i // 4) % 8]
    bumbo(t, 0.75 if i < 32 else 0.9)
    if i >= 32: baixo(t, tri, 0.8); chimbais(t, 0.35, fechado=i >= 48)
    if i % 4 == 0 and i >= 16: pad(t, BAR, tri, 0.3, 1.0)
ev('pratos', t0 + 32 * B, S.prato, 0.5)
C_CX += [(t0 + 16 * BAR, 6000)]; C_PAD += [(t0 + 16 * BAR, 3000)]

# 2. groove: a caixinha virando gancho, palmas, arpejo, pad bombeando
t0 = secao('groove', 16)
for k in range(2): caixa_musica(t0 + k * 8 * BAR, 0.9)
for i in range(64):
    t = t0 + i * B; tri = INTRO_CH[(i // 4) % 8]
    bumbo(t, 0.9); baixo(t, tri, 0.85); chimbais(t, 0.45)
    if i % 2: ev('palma', t, S.palma, 0.6)
    if i >= 32: arp(t, tri, 0.35 + 0.15 * (i - 32) / 32, i)
    if i % 4 == 0: pad(t, BAR, tri, 0.4, 0.2)
for k in (0, 32): ev('pratos', t0 + k * B, S.prato, 0.6)
rufo(t0 + 56 * B, 8, 0.7)
C_ARP += [(t0 + 32 * B, 1500), (t0 + 64 * B, 6000)]; C_PAD += [(t0 + 16 * BAR, 6000)]

# 3. breakdown 1: o tema A no piano (c. 12–19, mp), pad e a caixinha lá no alto, sem bumbo
t0 = secao('breakdown 1 (tema A, c. 12–19)', 8)
tocar_piano(12, 19, t0, 0.7)
for n in range(12, 20):
    for h in (0, 1): pad(t0 + ((n - 12) * 4 + 2 * h) * B, 2 * B, ACH[n, h], 0.35, 0.8)
ev('fx', t0, S.impacto, 0.6); ev('pratos', t0, S.prato, 0.6)
C_PAD += [(t0, 2500), (t0 + 8 * BAR, 2500)]

# 4. build 1: o motivo grave (c. 20–27) no piano + arpejo abrindo, bumbo abafado, rufo + riser
t0 = secao('build 1 (c. 20–27)', 8)
tocar_piano(20, 27, t0, 0.75)
for i in range(32):
    t = t0 + i * B; n = 20 + i // 4; tri = ch(n, i % 4)
    arp(t, tri, 0.45 + 0.4 * i / 32, i)
    ev('bumbof', t, S.bumbo, 0.5 + 0.5 * i / 32)
    if i % 4 == 0: pad(t, BAR, tri, 0.45, 0.4)
rufo(t0 + 16 * B, 16, 0.8)
C_ARP += [(t0, 900), (t0 + 8 * BAR, 9000)]; C_PAD += [(t0, 2500), (t0 + 8 * BAR, 7000)]
silencio()

# 5. DROP 1: o refrão (c. 28–43) no lead supersaw
t0 = secao('DROP 1 (refrão, c. 28–43)', 16)
lead(28, 43, t0, 1.0); lead(28, 43, t0, 0.35, oit=-12)
drums_drop(t0, 28, 43, 1.0)
ev('fx', t0, S.impacto, 0.9)
C_ARP += [(t0, 7000), (t0 + 16 * BAR, 7000)]

# 6. breakdown principal: a ponte (c. 44–59) — piano, cordas, coro; c. 52–59 vira o build gigante
t0 = secao('breakdown (ponte, c. 44–51)', 8)
tocar_piano(44, 51, t0, 0.75)
for n in range(44, 52):
    for h in (0, 1):
        tri = ACH[n, h]; tt = t0 + ((n - 44) * 4 + 2 * h) * B
        pad(tt, 2 * B, tri, 0.4, 0.8)
        for m in voicing(tri, 50): ev('cordas', tt, S.nota_arco, m, 2 * B * 0.98, 0.55)
        for j, m in enumerate(voicing(tri, 64)): ev('coroq', tt, S.nota_coro, m, 2 * B * 0.95, 0.45, pan=(j - 1) * 0.45)
ev('fx', t0, S.impacto, 0.6); ev('pratos', t0, S.prato, 0.5)
C_PAD += [(t0, 2000)]
t1 = secao('build 2 (c. 52–59)', 8)
tocar_piano(52, 59, t1, 0.65)
lead(52, 59, t1, 0.7, faixa='leadf')
for i in range(32):
    t = t1 + i * B; n = 52 + i // 4; tri = ch(n, i % 4)
    arp(t, tri, 0.5 + 0.4 * i / 32, i)
    if i >= 8: ev('bumbof', t, S.bumbo, 0.5 + 0.5 * (i - 8) / 24)
    if i % 2 == 0:
        pad(t, 2 * B, tri, 0.35, 0.3)
        for j, m in enumerate(voicing(tri, 64)): ev('coroq', t, S.nota_coro, m, 2 * B * 0.95, 0.35 + 0.2 * i / 32, pan=(j - 1) * 0.45)
rufo(t1 + 8 * B, 24, 0.8)
C_ARP += [(t1, 1000), (t1 + 8 * BAR, 10000)]; C_PAD += [(t1, 2000), (t1 + 8 * BAR, 9000)]; C_LF += [(t1, 500), (t1 + 8 * BAR, 9000)]
silencio()

# 7. DROP 2: refrão ff (c. 60–74) + o clímax (c. 75–83), lead dobrado na 8ª, coro, ride
t0 = secao('DROP 2 (refrão ff, c. 60–74)', 15)
lead(60, 74, t0, 1.0); lead(60, 74, t0, 0.45, oit=-12)
drums_drop(t0, 60, 74, 1.0, ride=True)
for n in range(60, 75):
    for h in (0, 1):
        for j, m in enumerate(voicing(ACH[n, h], 64)): ev('coroq', t0 + ((n - 60) * 4 + 2 * h) * B, S.nota_coro, m, 2 * B * 0.95, 0.5, pan=(j - 1) * 0.45)
ev('fx', t0, S.impacto, 1.0)
t1 = secao('CLÍMAX (c. 75–83)', 9)
lead(75, 83, t1, 1.0); lead(75, 83, t1, 0.5, oit=-12)
for t, d, m in janela(MEL, 75, 83, t1): ev('cx', t, caixinha, m, 0.55, pan=0.3)
drums_drop(t1, 75, 83, 1.0, ride=True)
for n in range(75, 84):
    for h in (0, 1):
        for j, m in enumerate(voicing(ACH[n, h], 64)): ev('coroq', t1 + ((n - 75) * 4 + 2 * h) * B, S.nota_coro, m, 2 * B * 0.95, 0.6, pan=(j - 1) * 0.45)
ev('pratos', t1, S.prato, 0.9); ev('fx', t1, S.impacto, 0.8)
C_ARP += [(t0, 9000), (t1 + 9 * BAR, 9000)]

# 8. outro: o refrão final (c. 84–98) com a bateria saindo; depois a caixinha sozinha
t0 = secao('outro (c. 84–98)', 15)
lead(84, 98, t0, 0.75)
tocar_piano(84, 98, t0, 0.6)
for i in range(60):
    t = t0 + i * B; n = 84 + i // 4; tri = ch(n, i % 4); fr = i / 60
    if i < 32:
        bumbo(t, 0.9); baixo(t, tri, 0.9); chimbais(t, 0.5, fechado=i < 16)
        if i % 2: ev('palma', t, S.palma, 0.7)
    arp(t, tri, 0.5 * (1 - 0.7 * fr), i)
    if i % 2 == 0: pad(t, 2 * B, tri, 0.55 * (1 - 0.4 * fr), 0.3)
ev('pratos', t0 + 32 * B, S.prato, 0.5)
C_ARP += [(t0, 7000), (t0 + 15 * BAR, 1200)]; C_PAD += [(t0, 7000), (t0 + 15 * BAR, 2500)]
t0 = secao('fim (a caixinha sozinha)', 8)
caixa_musica(t0, 0.75)
for k, tri in enumerate(INTRO_CH): pad(t0 + k * BAR, BAR, tri, 0.25 * (1 - k / 10), 1.0)
pad(t0 + 8 * BAR, 3.0, (5, 9, 0), 0.2, 1.0)
ev('cx', t0 + 8 * BAR, caixinha, 77, 0.6); ev('cx', t0 + 8 * BAR, caixinha, 84, 0.4)
C_CX += [(t0 - 0.01, 6000), (t0 + 8 * BAR, 6000)]
DUR = cur + 8.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for nome, a, b in FORMA: print(f'  {int(a // 60)}:{a % 60:04.1f}  {nome}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação, render, mix
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA) / S.SR
def curva(p):
    xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=np.float32)
GATE = np.ones(NA, dtype=np.float32)
for a, b in DROPS:
    i0, i1 = int(a * S.SR), int(b * S.SR); x = (TT[i0:i1] - a) / SEMI
    GATE[i0:i1] = PADRAO[x.astype(int) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(np.float32)
MUDO = np.ones(NA, dtype=np.float32)
for a, b in SIL:
    i0, i1 = int(a * S.SR), int(b * S.SR); MUDO[i0:i0 + 300] = np.linspace(1, 0, 300); MUDO[i0 + 300:i1] = 0
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []): S.somar(x, np.asarray(fn(*args), dtype=np.float32), t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def sc(x, prof, solta=0.16): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db)); x *= MUDO[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
entra(sc(S.delay_pingpong(S.lp_var(render('cx'), curva(C_CX), q=0.8), B * 3 / 4, 0.4, corte=6000), 0.3), -20, 0.5)
entra(sc(S.delay_pingpong(S.lp_var(S.hp(render('arp'), 200), curva(C_ARP), q=1.4), B * 3 / 4, 0.35, corte=4000), 0.5), -22, 0.35)
entra(sc(S.lp_var(render('pad'), curva(C_PAD), q=0.9), 0.7), -22, 0.5)
entra(sc(S.hp(render('gate'), 150), 0.35) * GATE[:, None], -19, 0.35)
entra(render('piano'), -19, 0.55)
entra(S.hp(render('cordas'), 80), -23, 0.6)
entra(sc(S.hp(S.formante_aah(render('coroq')), 200), 0.4), -23, 0.7)
entra(sc(S.delay_pingpong(S.hp(render('lead'), 250), B * 3 / 4, 0.3, corte=4500), 0.4), -16, 0.45)
entra(sc(S.lp_var(S.hp(render('leadf'), 250), curva(C_LF), q=1.2), 0.3), -20, 0.5)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.12), -18)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 260), -19)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(S.hp(render('ride'), 5000), -31, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -25, 0.2)
entra(S.lp(render('fx'), 9000), -24, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=4.0, escuro=7000, pre=0.03) * MUDO[:, None], -19); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for nome, a, b in FORMA: print(f'  {nome:34s} {db(a + 0.02, b - 0.02):6.1f} dB')
