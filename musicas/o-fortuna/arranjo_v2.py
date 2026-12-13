"""O Fortuna (Orff, Carmina Burana) — v2: TRANCE épico/uplifting a 138 bpm (A Beat of Hope).
O Orff REPENSADO na forma da pista (como a Lacrimosa – Eclipse): o ostinato Ré–Lá vira o arpejo, o coro vira o tema.
Um bumbo por MÍNIMA do Orff (3 por compasso de 3/2): as notas ficam intactas, só o agrupamento muda.
  intro (16) → groove (16) → breakdown 1: "O Fortuna!" c. 1–4 no andamento lento original, sem bumbo →
  build 1: "Semper crescis" pp c. 5–28, rufo + riser → 1 tempo de silêncio → DROP 1: f subito c. 61–76 ×2, lead supersaw →
  breakdown 2: pp c. 29–44 → build 2: c. 45–60 → silêncio → DROP 2: ff c. 77–92 ×2 → fim: Ré maior c. 93–101.
Acordes (o Orff é uníssono sobre o pedal Ré–Lá): derivados da melodia — Fá → Rém, Mi → Dó, Lá → Fá, Sol→Fá → Sol m,
cadência → Lá; o fim em Ré maior.
Uso: python arranjo_v2.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S

P = {p['nome']: p['notas'] for p in json.load(open(AQUI / 'dados/partes.json'))['pautas']}
NC = 101
def tam(n): return 12 if n <= 4 else 6                  # em semínimas: 3/1 nos c. 1–4, depois 3/2
BPM = 138; BEAT = 60 / BPM; SQ = BEAT / 2               # 1 tempo = 1 mínima do Orff; SQ = a semínima
SEMI = BEAT / 4                                          # semicolcheia da pista

def coro(nome):
    """notas (compasso, tempo, dur, midi) da voz, todas as do divisi; ligaduras e o Ré do fim juntados"""
    out = []
    for n, t, d, ms, liga, ex in sorted(P[nome], key=lambda e: (e[0], e[1])):
        for m in ms:
            ab = [i for i, o in enumerate(out) if o[3] == m and (o[4] or n >= 94) and
                  abs(sum(tam(k) for k in range(o[0], n)) + t - (o[1] + o[2])) < 1e-3]
            if ab: i = ab[-1]; out[i] = (out[i][0], out[i][1], out[i][2] + d, m, liga); continue
            out.append((n, t, d, m, liga))
    return out
VOZES = (('Soprano', 0.15, 1.0), ('Contralto', -0.35, 0.85), ('Tenor', 0.35, 0.85), ('Baixo', -0.1, 1.0))
CORO = {v: coro(v) for v, _, _ in VOZES}

# ---------------------------------------------------------------- harmonia
CH = {'Dm': (2, (2, 5, 9)), 'C': (0, (0, 4, 7)), 'Gm': (7, (7, 10, 2)), 'A': (9, (9, 1, 4)),
      'Bb': (10, (10, 2, 5)), 'F': (5, (5, 9, 0)), 'D': (2, (2, 6, 9))}
ESPECIAL = {11: 'Gm', 19: 'Gm', 35: 'Gm', 43: 'Gm', 67: 'Gm', 75: 'Gm', 12: 'A', 20: 'A', 36: 'A', 44: 'A', 68: 'A',
            76: 'A', 26: 'Bb', 27: 'A', 28: 'Dm', 50: 'Bb', 51: 'Gm', 52: 'C', 58: 'Bb', 59: 'A', 60: 'Dm',
            82: 'C', 83: 'Gm', 84: 'A', 90: 'C', 91: 'Bb', 92: 'A'}
def acorde(n):
    if n >= 93: return 'D'
    if n in ESPECIAL: return ESPECIAL[n]
    sop = [(d, m) for c, t, d, m, l in CORO['Soprano'] if c == n]
    pc = min(sop, key=lambda x: (-x[0], x[1]))[1] % 12 if sop else 2   # a nota mais longa (a de baixo no divisi)
    return {5: 'Dm', 4: 'C', 9: 'F', 7: 'C', 2: 'Dm'}.get(pc, 'Dm')
def em(pc, lo): return lo + (pc - lo) % 12
def voicing(ch): r, pcs = CH[ch]; return [em(r, 45)] + sorted(em(p, 57) for p in pcs)
PROG = ['Dm', 'C', 'Dm', 'C', 'Bb', 'C', 'Gm', 'A']    # intro/groove: o caminho do drop, um acorde por compasso 4/4

# ---------------------------------------------------------------- eventos e helpers
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
KICKS = []
FORMA = []; SILENCIOS = []; DROPS = []
CORTE_ARP = [(0, 350)]; CORTE_PAD = [(0, 900)]
cursor = 0.0
def secao(nome, dur):
    global cursor
    t0 = cursor; FORMA.append((nome, t0, t0 + dur)); cursor += dur; return t0

def bumbo(tb, v=1.0): ev('bumbo', tb, S.bumbo, v); KICKS.append(tb)
def baixo(tb, ch, v=1.0):                               # baixo rolante: as 3 semicolcheias entre os bumbos
    r = em(CH[ch][0], 33)
    for s in (1, 2, 3): ev('baixo', tb + s * SEMI, S.nota_baixo, r, SEMI * 0.8, v)
def arp(tb, ch, v):                                      # o ostinato Ré–Lá do Orff em semicolcheias (segue a raiz)
    r = em(CH[ch][0], 45) if CH[ch][0] != 2 else 50
    for s, m in enumerate((r, r + 7, r + 12, r + 7)):
        ev('arp', tb + s * SEMI, S.nota_pluck, m, v * (1 if s == 0 else 0.72), 0.15, pan=(-0.35, 0.35)[s % 2])
def pad(t0, dur, ch, v, ataque=0.4, faixa='pad'):
    for m in voicing(ch): ev(faixa, t0, S.nota_pad, m, dur, v, ataque, 1.2 if faixa == 'pad' else 0.25)
    if faixa == 'gate': ev(faixa, t0, S.nota_pad, voicing(ch)[-1] + 12, dur, v * 0.6, ataque, 0.25)
def chimbais(tb, v, fechado=True):
    if fechado:
        for s in range(4): ev('chimbal', tb + s * SEMI, S.chimbal, False, v * (0.9 if s == 2 else 0.5), pan=0.25)
    ev('aberto', tb + BEAT / 2, S.chimbal, True, v, pan=-0.15)
def palma(tb, v=1.0): ev('palma', tb, S.palma, v)
def rufo(t0, nb):                                        # rufo de caixa acelerando + riser, nb tempos
    k = 0.0
    while k < nb - 1e-6:
        fr = k / nb
        ev('caixa', t0 + k * BEAT, S.caixa, 0.15 + 0.85 * fr ** 1.4)
        k += 1 if fr < 1 / 3 else 0.5 if fr < 2 / 3 else 0.25 if fr < 5 / 6 else 0.125
    ev('fx', t0, S.subida, nb * BEAT, 0.9)
def golpe(t, v=1.0, prato=True):                         # o "BUM" orquestral: gran cassa + tímpano + impacto
    ev('martelo', t, S.gran_cassa, v); ev('timpano', t, S.timpano, 38, v); ev('fx', t, S.impacto, 0.8 * v)
    if prato: ev('pratos', t, S.prato, 0.8 * v)

def orff(a, b, t0):
    """o Orff (c. a..b) no grid da pista: (voz, tempo, dur, midi, compasso); fim cortado no fim da seção"""
    fim = t0 + (b - a + 1) * 6 * SQ; out = []
    for v, _, _ in VOZES:
        for n, t, d, m, l in CORO[v]:
            if a <= n <= b:
                tt = t0 + ((n - a) * 6 + t) * SQ
                out.append((v, tt, min(d * SQ, fim - tt), m, n))
    return out
def tempos(a, b, t0): return [(t0 + ((n - a) * 3 + j) * BEAT, n, (n - a) * 3 + j) for n in range(a, b + 1) for j in range(3)]
def canta(notas, vel, oitava=False, art=0.92):
    for v, tt, d, m, n in notas:
        pan, gv = next((p, g) for nome, p, g in VOZES if nome == v)
        ev('coro', tt, S.nota_coro, m, d * art, vel * gv, pan=pan)
        if oitava and v == 'Baixo': ev('coro', tt, S.nota_coro, m - 12, d * art, 0.6 * vel)
def lead(notas, vel, oit=0, faixa='lead'):
    sop = [x for x in notas if x[0] == 'Soprano']
    topo = {}
    for v, tt, d, m, n in sop: topo[tt] = max(topo.get(tt, (0, 0, 0)), (m, d, n))
    for tt, (m, d, n) in topo.items(): ev(faixa, tt, S.nota_lead, m + oit, d * 0.9, vel)
def pads_orff(a, b, t0, v, faixa, ataque=0.4):
    for n in range(a, b + 1): pad(t0 + (n - a) * 3 * BEAT, 3 * BEAT * (0.97 if faixa == 'gate' else 1.0), acorde(n), v, ataque, faixa)

# ---------------------------------------------------------------- 1. intro (16 compassos)
t0 = secao('intro', 64 * BEAT)
for k in range(64):
    tb = t0 + k * BEAT; bar = k // 4; ch = PROG[bar % 8]
    bumbo(tb, 0.8 if bar < 8 else 0.95)
    arp(tb, ch, 0.55 + 0.3 * k / 64)
    if bar >= 4: chimbais(tb, 0.25 + 0.2 * (bar >= 8), fechado=bar >= 8)
    if bar >= 8: baixo(tb, ch, 0.85)
    if bar >= 12 and k % 4 == 0: pad(tb, 4 * BEAT, ch, 0.3, 1.2)
ev('pratos', t0 + 32 * BEAT, S.prato, 0.5)
CORTE_ARP += [(t0 + 64 * BEAT, 1800)]

# ---------------------------------------------------------------- 2. groove (16 compassos)
t0 = secao('groove', 64 * BEAT)
for k in range(64):
    tb = t0 + k * BEAT; bar = k // 4; ch = PROG[bar % 8]
    bumbo(tb); baixo(tb, ch); arp(tb, ch, 0.8); chimbais(tb, 0.55)
    if k % 2: palma(tb, 0.8)
    if k % 4 == 0:
        pad(tb, 4 * BEAT, ch, 0.6, 0.3)
        if bar >= 8:
            for j, m in enumerate(voicing(ch)[1:]): ev('coroq', tb, S.nota_coro, m + 12, 4 * BEAT * 0.95, 0.5, pan=(j - 1) * 0.45)
for k in (0, 32): ev('pratos', t0 + k * BEAT, S.prato, 0.6)
rufo(t0 + 56 * BEAT, 8)
CORTE_ARP += [(t0 + 64 * BEAT, 6000)]; CORTE_PAD += [(t0, 900), (t0 + 64 * BEAT, 4000)]

# ---------------------------------------------------------------- 3. breakdown 1: "O Fortuna!" (c. 1–4, mínima 60, fermata)
Q1 = 0.5; PAUSA1 = {2: 0.35}; FERM = (4, 8, 1.6)
T1 = {1: 0.0}
for n in range(1, 5):
    T1[n + 1] = T1[n] + 12 * Q1 + (4 * Q1 * (FERM[2] - 1) if n == 4 else 0) + PAUSA1.get(n, 0)
def t1(n, t): return T1[n] + t * Q1 + (max(0, t - FERM[1]) * Q1 * (FERM[2] - 1) if n == 4 else 0)
t0 = secao('breakdown 1 (O Fortuna!)', T1[5] + 1.5)
for v, pan, gv in VOZES:
    for n, t, d, m, l in CORO[v]:
        if n > 4: continue
        a, b = t0 + t1(n, t), t0 + t1(n, min(t + d, 12))
        ev('coro', a, S.nota_coro, m, (b - a) * 0.96, gv, pan=pan)
        if v == 'Baixo': ev('coro', a, S.nota_coro, m - 12, (b - a) * 0.96, 0.6)
        ev('metais', a, S.nota_metais, m - (12 if v in ('Soprano', 'Contralto') else 0), (b - a) * 0.9, 0.5, pan=-pan)
        if v in ('Soprano', 'Tenor'): ev('pad', a, S.nota_pad, m, (b - a) * 0.95, 0.35, 0.05, 1.5)
for n in range(1, 5):
    raiz = 38 if n <= 2 else 33
    ev('metais', t0 + t1(n, 0), S.nota_metais, raiz + 12, (t1(n, 12) - t1(n, 0)) * 0.95, 0.65)
    ev('cordas', t0 + t1(n, 0), S.nota_arco, raiz, (t1(n, 12) - t1(n, 0)) * 0.95, 0.8)
    ev('sub', t0 + t1(n, 0), S.nota_baixo, raiz, (t1(n, 12) - t1(n, 0)) * 0.9, 0.9)
    golpe(t0 + t1(n, 0), 1.0 if n in (1, 3) else 0.75)
    for b in sorted({t for c, t, d, m, l in CORO['Soprano'] if c == n}):
        ev('timpano', t0 + t1(n, b), S.timpano, 38 if n <= 2 else 45, 0.6)
CORTE_PAD += [(t0, 7000)]

# ---------------------------------------------------------------- 4. build 1: "Semper crescis" pp (c. 5–28)
t0 = secao('build 1 (pp c. 5–28)', 72 * BEAT)
canta(orff(5, 28, t0), 0.32, art=0.75)
pads_orff(5, 28, t0, 0.35, 'pad', 0.8)
for tb, n, k in tempos(5, 28, t0):
    arp(tb, acorde(n), 0.5 + 0.4 * k / 72)
    if k >= 24: ev('bumbof', tb, S.bumbo, 0.6 + 0.4 * (k - 24) / 48)
    if k % 3 == 0: ev('sub', tb, S.nota_baixo, em(CH[acorde(n)][0], 33), 3 * BEAT * 0.9, 0.5)
rufo(t0 + 48 * BEAT, 24)
CORTE_ARP += [(t0, 450), (t0 + 72 * BEAT, 9000)]; CORTE_PAD += [(t0, 800), (t0 + 72 * BEAT, 6000)]

def silencio():
    t0 = secao('silêncio', BEAT); SILENCIOS.append((t0, t0 + BEAT))

def drop(a, b, nome, rep, ff):
    t0 = secao(nome, (b - a + 1) * 3 * BEAT); DROPS.append((t0, t0 + (b - a + 1) * 3 * BEAT))
    notas = orff(a, b, t0)
    canta(notas, 0.8 if ff else 0.5, oitava=ff, art=0.9)
    lead(notas, 0.9)
    if rep or ff: lead(notas, 0.4 if not ff else 0.5, oit=12 if not ff else -12)
    if ff:
        for v, tt, d, m, n in notas:
            if v in ('Soprano', 'Tenor'): ev('metais', tt, S.nota_metais, m - 12, d * 0.85, 0.6)
            if v == 'Soprano' and rep: ev('sino', tt, S.nota_pluck, m + 12, 0.5, 0.5, pan=0.3)
    pads_orff(a, b, t0, 0.8, 'gate', 0.01)
    for tb, n, k in tempos(a, b, t0):
        ch = acorde(n)
        bumbo(tb); baixo(tb, ch); arp(tb, ch, 0.6); chimbais(tb, 0.7)
        if k % 2: palma(tb, 0.9)
        if k % 3 == 0: ev('timpano', tb, S.timpano, 38 if n % 2 else 45, 0.55 if ff else 0.35)
        if ff and k % 3 == 0: ev('martelo', tb, S.gran_cassa, 0.55)
        if k % 12 == 0 and k: ev('pratos', tb, S.prato, 0.45)
    golpe(t0, 1.0 if rep == 0 else 0.7)
    CORTE_ARP.extend([(t0, 9000), (t0 + (b - a + 1) * 3 * BEAT, 9000)]); CORTE_PAD.extend([(t0, 9000), (t0 + (b - a + 1) * 3 * BEAT, 9000)])

silencio()
drop(61, 76, 'DROP 1 (f, c. 61–76)', 0, False)
drop(61, 76, 'DROP 1b (c. 61–76)', 1, False)

# ---------------------------------------------------------------- 7. breakdown 2: pp c. 29–44
t0 = secao('breakdown 2 (pp c. 29–44)', 48 * BEAT)
canta(orff(29, 44, t0), 0.38, art=0.8)
pads_orff(29, 44, t0, 0.5, 'pad', 1.0)
for tb, n, k in tempos(29, 44, t0):
    arp(tb, acorde(n), 0.55)
    if k % 3 == 0: ev('sub', tb, S.nota_baixo, em(CH[acorde(n)][0], 33), 3 * BEAT * 0.9, 0.6)
    if k % 6 == 0: ev('timpano', tb, S.timpano, 38, 0.25)
ev('fx', t0, S.impacto, 0.5); ev('pratos', t0, S.prato, 0.5)
CORTE_ARP += [(t0, 700), (t0 + 48 * BEAT, 1400)]; CORTE_PAD += [(t0, 2500), (t0 + 48 * BEAT, 1500)]

# ---------------------------------------------------------------- 8. build 2: c. 45–60
t0 = secao('build 2 (c. 45–60)', 48 * BEAT)
canta(orff(45, 60, t0), 0.5, art=0.8)
pads_orff(45, 60, t0, 0.5, 'pad', 0.5)
for tb, n, k in tempos(45, 60, t0):
    arp(tb, acorde(n), 0.6 + 0.35 * k / 48)
    ev('bumbof', tb, S.bumbo, 0.6 + 0.4 * k / 48)
    if k % 3 == 0: ev('sub', tb, S.nota_baixo, em(CH[acorde(n)][0], 33), 3 * BEAT * 0.9, 0.6)
rufo(t0 + 24 * BEAT, 24)
CORTE_ARP += [(t0, 1400), (t0 + 48 * BEAT, 11000)]; CORTE_PAD += [(t0, 1500), (t0 + 48 * BEAT, 8000)]

silencio()
drop(77, 92, 'DROP 2 (ff, c. 77–92)', 0, True)
drop(77, 92, 'DROP 2b (ff, c. 77–92)', 1, True)

# ---------------------------------------------------------------- 11. fim: Ré maior (c. 93–101)
t0 = secao('fim (c. 93–101)', 25 * BEAT)
canta(orff(93, 101, t0), 0.9, oitava=True, art=1.0)
for tb, n, k in tempos(93, 100, t0):
    bumbo(tb); baixo(tb, 'D'); chimbais(tb, 0.7); ev('timpano', tb, S.timpano, 38 if k % 2 == 0 else 45, 0.6)
    if k % 2: palma(tb, 0.9)
    for m in voicing('D') + [74]: ev('stab', tb, S.nota_pad, m, BEAT * 0.45, 0.9, 0.004, 0.25)
    if k % 3 == 0: ev('martelo', tb, S.gran_cassa, 0.8 if k else 1.0)
    if k % 6 == 0: ev('pratos', tb, S.prato, 0.6)
golpe(t0, 1.0)
tf = t0 + 24 * BEAT                                       # c. 101: o último acorde
for m in (38, 50, 57, 62, 66, 69): ev('metais', tf, S.nota_metais, m, 4.0, 1.0, pan=(m % 5 - 2) * 0.2)
for m in voicing('D') + [74, 78]: ev('pad', tf, S.nota_pad, m, 4.0, 0.9, 0.01, 3.0)
ev('cordas', tf, S.nota_arco, 26, 4.0, 1.0); ev('sub', tf, S.nota_baixo, 26, 3.0, 1.0)
golpe(tf, 1.0); ev('bumbo', tf, S.bumbo, 1.0); ev('caixa', tf, S.caixa, 1.0)
CORTE_ARP += [(cursor, 9000)]; CORTE_PAD += [(cursor, 9000)]
DUR = cursor + 7.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for nome, a, b in FORMA: print(f'  {int(a // 60)}:{a % 60:04.1f}  {nome}')
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação, render e mix (uma faixa por vez)
NA = int(DUR * S.SR) + S.SR
TT = np.arange(NA) / S.SR
def curva(pontos):
    xs, ys = zip(*sorted(pontos, key=lambda p: p[0]))
    return np.exp(np.interp(TT, xs, np.log(ys))).astype(np.float32)
C_ARP = curva(CORTE_ARP); C_PAD = curva(CORTE_PAD)
PADRAO = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=np.float32)   # trance gate em semicolcheias
GATE = np.ones(NA, dtype=np.float32)
for a, b in DROPS:
    i0, i1 = int(a * S.SR), int(b * S.SR); x = (TT[i0:i1] - a) / SEMI
    GATE[i0:i1] = PADRAO[x.astype(int) % 16] * ((x % 1) < 0.78)
GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(np.float32)
SIL = np.ones(NA, dtype=np.float32)
for a, b in SILENCIOS:
    i0, i1 = int(a * S.SR), int(b * S.SR); SIL[i0:i0 + 300] = np.linspace(1, 0, 300); SIL[i0 + 300:i1] = 0
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        S.somar(x, fn(*args).astype(np.float32), t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
def sc(x, prof, solta=0.16): return S.sidechain(x, KICKS, prof, solta).astype(np.float32)
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db)); x *= SIL[:, None]
    mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
entra(sc(S.delay_pingpong(S.lp_var(S.hp(render('arp'), 150), C_ARP, q=1.5), BEAT * 3 / 4, 0.35, corte=3500), 0.5), -21, 0.35)
entra(sc(S.lp_var(render('pad'), C_PAD, q=0.9), 0.7), -22, 0.5)
entra(sc(S.hp(render('gate'), 120), 0.35) * GATE[:, None], -19, 0.35)
entra(sc(render('stab'), 0.3), -18, 0.35)
entra(sc(S.hp(S.formante_aah(render('coroq')), 160), 0.5), -24, 0.7)
entra(S.hp(S.formante_aah(render('coro')), 110), -17, 0.85)
entra(sc(S.delay_pingpong(S.hp(render('lead'), 250), BEAT * 3 / 4, 0.25, corte=4000), 0.4), -17, 0.4)
entra(render('metais'), -21, 0.45)
entra(S.hp(render('cordas'), 50), -23, 0.5)
entra(S.hp(render('sino'), 800), -27, 0.5)
entra(sc(S.lp(render('baixo'), 2500), 0.85, 0.12), -18)
entra(S.lp(render('sub'), 220), -22)
entra(render('bumbo'), -15)
entra(S.lp(render('bumbof'), 260), -19)
entra(render('palma'), -21, 0.2)
entra(render('chimbal'), -29)
entra(render('aberto'), -27, 0.1)
entra(render('caixa'), -21, 0.2)
entra(render('pratos'), -25, 0.2)
entra(render('martelo'), -19, 0.4)
entra(render('timpano'), -21, 0.4)
entra(S.lp(render('fx'), 9000), -24, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=4.5, escuro=6000, pre=0.04) * SIL[:, None], -19); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for nome, a, b in FORMA: print(f'  {nome:28s} {db(a + 0.02, b - 0.02):6.1f} dB')
