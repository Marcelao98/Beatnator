"""O Fortuna (Orff, Carmina Burana) — o REMIX, na fórmula aprovada no Dies irae (A Beat of Hope).
  1. abertura: remix eletrônico leve em crescendo com o material do pp (c. 5–12): o ostinato Ré–Lá num pluck filtrado,
     o tema sussurrado num pluck, pad e coro "aah"; batida entrando aos poucos, rufo + riser.
  2. para. 1 compasso de silêncio.
  3. o Orff FIEL, c. 1–101 na ordem, com os andamentos da partitura (mínima 60 / 126 / 144 / 160), a fermata do c. 4 e
     as respirações; o coro é a partitura (dados/partes.json, leitura conferida do Golden Fortuna no Retronator); a
     orquestra é a do arranjo do Retronator (pedal e trombones na introdução, ostinato Ré–Lá em pizz, cordas no pp,
     arco no f, glockenspiel no ff, Ré maior martelado no fim). Bateria pesada por cima seguindo o Orff: golpes na
     introdução, quase nada no pp (só tímpano e um pulso que cresce), o f subito no c. 61, tudo no ff, martelos no fim.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S

P = {p['nome']: p['notas'] for p in json.load(open(AQUI / 'dados/partes.json'))['pautas']}
NC = 101
def tam(n): return 12 if n <= 4 else 6                  # 3/1 nos 4 primeiros, depois 3/2 (em semínimas)
def minima(n): return 60 if n <= 4 else 126 if n <= 60 else 144 if n <= 92 else 160
def q(n): return 30 / minima(n)                         # duração da semínima
PAUSA = {2: 0.35, 4: 0.55, 60: 0.3}
FERMATA = (4, 8, 1.6)                                   # c. 4, a partir da semínima 8, ×1,6
def nivel(n): return 1.0 if n <= 4 else 0.32 if n < 45 else 0.42 if n <= 60 else 0.8 if n <= 76 else 1.0

# ---------------------------------------------------------------- tempo
INTRO_SRC = [5, 6, 7, 8, 9, 10, 11, 12] * 4             # a abertura: 32 compassos sobre o material do c. 5–12
QI = q(5)
T_SILENCIO = len(INTRO_SRC) * 6 * QI
T0 = {1: T_SILENCIO + 6 * QI}                           # 1 compasso de silêncio
for n in range(1, NC + 1):
    d = tam(n) * q(n) + (((tam(n) - FERMATA[1]) * q(n) * (FERMATA[2] - 1)) if n == FERMATA[0] else 0)
    T0[n + 1] = T0[n] + d + PAUSA.get(n, 0)
def T(n, t):
    x = T0[n] + t * q(n)
    if n == FERMATA[0] and t > FERMATA[1]: x += (t - FERMATA[1]) * q(n) * (FERMATA[2] - 1)
    return x
T_FIM = T0[NC + 1]
DUR = T_FIM + 8.0
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); o Orff entra em {T0[1]:.1f} s', flush=True)

def coro(nome):
    """notas (compasso, tempo, dur, midi) da voz, todas as notas do divisi; ligaduras e o Ré do fim juntados"""
    out = []
    for n, t, d, ms, liga, ex in sorted(P[nome], key=lambda e: (e[0], e[1])):
        for m in ms:
            ab = [i for i, o in enumerate(out) if o[3] == m and (o[4] or n >= 94) and
                  abs(sum(tam(k) for k in range(o[0], n)) + t - (o[1] + o[2])) < 1e-3]
            if ab: i = ab[-1]; out[i] = (out[i][0], out[i][1], out[i][2] + d, m, liga); continue
            out.append((n, t, d, m, liga))
    return out
CORO = {v: coro(v) for v in ('Soprano', 'Contralto', 'Tenor', 'Baixo')}
def dur_s(n, t, d):                                     # duração em segundos (pode atravessar compassos)
    fim_n, fim_t = n, t + d
    while fim_n <= NC and fim_t > tam(fim_n) + 1e-6: fim_t -= tam(fim_n); fim_n += 1
    return (T(fim_n, fim_t) if fim_n <= NC else T_FIM) - T(n, t)

EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))

# ---------------------------------------------------------------- 1. abertura
def pcs_coro(n):
    return sorted({m % 12 for v in CORO.values() for c, t, d, m, l in v if c == n} | {2, 9})
for k, src in enumerate(INTRO_SRC):
    t0 = k * 6 * QI; fase = k // 8
    for j in range(6):                                  # o ostinato Ré–Lá em colcheias (2 por semínima) num pluck
        for h in range(2):
            m = (50 if j % 2 == 0 else 57) + (12 if h else 0)
            ev('riff', t0 + (j + h / 2) * QI, S.nota_pluck, m, 0.7 if h == 0 else 0.45, 0.14 + 0.03 * fase, pan=-0.3 if h else 0.3)
    for m in sorted(50 + ((pc - 50) % 12) for pc in pcs_coro(src))[:4]:
        ev('pad', t0, S.nota_pad, m, 6 * QI, 0.45, 0.8, 1.5)
    if fase >= 1:
        for j, m in enumerate((62, 65, 69)): ev('coroq', t0, S.nota_coro, m, 6 * QI * 0.95, 0.5, pan=(j - 1) * 0.45)
    if fase >= 2:                                       # o tema sussurrado (soprano do c. 5–12) num pluck
        for c, t, d, m, l in CORO['Soprano']:
            if c == src: ev('tema', t0 + t * QI, S.nota_pluck, m + 12, 0.7, 0.35, pan=0.1)
        for j in range(6): ev('sub', t0 + j * QI, S.nota_baixo, 38 if j % 2 == 0 else 45, QI * 0.8, 0.9)
    for j in range(6):                                  # batida: nada -> bumbo na mínima 1 -> mínimas + chimbal + caixa
        tb = t0 + j * QI
        if fase >= 1 and j == 0: ev('bumbo', tb, S.bumbo_metal, 0.7)
        if fase >= 2 and j in (2, 4): ev('bumbo', tb, S.bumbo_metal, 0.6 + 0.15 * (fase - 2))
        if fase >= 2: ev('chimbal', tb + QI / 2, S.chimbal, False, 0.3, pan=0.3)
        if fase >= 2 and j == 3: ev('caixa', tb, S.caixa_pesada, 0.4)
T_BUILD = 24 * 6 * QI
tb = T_BUILD
while tb < T_SILENCIO - 0.01:
    fr = (tb - T_BUILD) / (T_SILENCIO - T_BUILD)
    ev('caixa', tb, S.caixa_pesada, 0.1 + 0.55 * fr ** 1.5)
    tb += QI * (2 if fr < 0.25 else 1 if fr < 0.5 else 0.5 if fr < 0.8 else 0.25)
ev('fx', T_BUILD, S.subida, T_SILENCIO - T_BUILD, 0.25)
for k in (8, 16, 24): ev('pratos', k * 6 * QI, S.prato, 0.3)

# ---------------------------------------------------------------- 3. o Orff
for v, pan, g in (('Soprano', 0.15, 1.0), ('Contralto', -0.35, 0.85), ('Tenor', 0.35, 0.85), ('Baixo', -0.1, 1.0)):
    for n, t, d, m, l in CORO[v]:
        art = 0.72 if 5 <= n <= 60 and d <= 2 else 0.86 if 61 <= n <= 92 and d <= 2 else 0.97
        ev('coro', T(n, t), S.nota_coro, m, dur_s(n, t, d) * art, g * nivel(n), pan=pan)
        if v == 'Baixo' and (n <= 4 or n >= 61): ev('coro', T(n, t), S.nota_coro, m - 12, dur_s(n, t, d) * art, 0.6 * nivel(n))
        if n <= 4 or n >= 77:                           # metais dobrando o coro no ff
            ev('metais', T(n, t), S.nota_metais, m - (12 if v in ('Soprano', 'Contralto') else 0), dur_s(n, t, d) * 0.9, 0.7, pan=-pan)
        if 77 <= n <= 92 and v == 'Soprano':            # glockenspiel
            ev('sino', T(n, t), S.nota_pluck, m + 12, 0.6, 0.5, pan=0.3)
# introdução: pedal de Ré (Lá no c. 3–4) nos trombones e nas cordas graves, atacado a cada acorde
for n in range(1, 5):
    raiz = 38 if n <= 2 else 33
    ev('metais', T(n, 0), S.nota_metais, raiz + 12, dur_s(n, 0, tam(n)) * 0.95, 0.9)
    for b in (0, 2): ev('cordas', T(n, b), S.nota_arco, raiz, dur_s(n, b, 2 if b == 0 else tam(n) - 2) * 0.95, 0.8)
for n in range(5, 93):                                  # o ostinato Ré–Lá em semínimas (pizz); 8ª acima do 29 em diante
    for j in range(6):
        m = 38 if j % 2 == 0 else 45
        ev('pizz', T(n, j), S.nota_pluck, m, 0.9 * (0.6 + 0.4 * nivel(n)), 0.12, pan=-0.2)
        if n >= 29: ev('pizz', T(n, j), S.nota_pluck, m + 12, 0.5 * (0.6 + 0.4 * nivel(n)), 0.1, pan=0.2)
    if 29 <= n <= 60: ev('cordas', T(n, 0), S.nota_arco, 50 if (n - 29) % 8 < 6 else 45, dur_s(n, 0, 6) * 0.98, 0.35)
    elif 61 <= n <= 76:
        for j in range(6): ev('cordas', T(n, j), S.nota_arco, 62 if j % 2 == 0 else 57, q(n) * 0.55, 0.6)
for n in range(93, NC + 1):                             # o fim: Ré maior martelado
    if n < NC:
        for j in range(6): ev('pizz', T(n, j), S.nota_pluck, 38 if j % 2 == 0 else 26, 1.0, 0.15)
        for j in (0, 2, 4):
            for m in (50, 57, 62, 66): ev('metais', T(n, j), S.nota_metais, m, q(n) * 1.8, 0.8, pan=(m % 5 - 2) * 0.2)
    else:
        for m in (38, 50, 57, 62, 66, 69): ev('metais', T(n, 0), S.nota_metais, m, 6 * q(n) + 2.5, 1.0, pan=(m % 5 - 2) * 0.2)
        ev('cordas', T(n, 0), S.nota_arco, 26, 6 * q(n) + 2.5, 1.0)

# ---------------------------------------------------------------- a bateria por cima, seguindo o Orff
for n in range(1, NC + 1):
    Tn = lambda t: T(n, t)
    if n <= 4:                                          # introdução: o BUM no 1 (o coro pausa) e um golpe em cada acorde
        tim = 38 if n <= 2 else 45
        ev('martelo', Tn(0), S.gran_cassa, 1.0); ev('timpano', Tn(0), S.timpano, tim, 1.0)
        ev('bumbo', Tn(0), S.bumbo_metal, 1.0); ev('pratos', Tn(0), S.prato, 0.9 if n in (1, 3) else 0.6)
        ev('fx', Tn(0), S.impacto, 0.8 if n in (1, 3) else 0.5)
        for b in sorted({t for c, t, d, m, l in CORO['Soprano'] if c == n}):
            ev('timpano', Tn(b), S.timpano, tim, 0.6); ev('bumbo', Tn(b), S.bumbo_metal, 0.85); ev('caixa', Tn(b), S.caixa_pesada, 0.7)
    elif n <= 60:                                       # pp: tímpano bem baixo a cada 2 compassos; o pulso cresce do 29 em diante
        if n % 2 == 1: ev('timpano', Tn(0), S.timpano, 38, 0.25 if n < 45 else 0.35)
        if n >= 29: ev('bumbo', Tn(0), S.bumbo_metal, 0.3 if n < 45 else 0.45)
        if n >= 45:
            for j in (2, 4): ev('bumbo', Tn(j), S.bumbo_metal, 0.35)
            for j in range(6): ev('chimbal', Tn(j + 0.5), S.chimbal, False, 0.12, pan=0.3)
    elif n <= 92:                                       # f subito (61) e ff (77): a batida inteira
        ff = n >= 77
        ev('martelo', Tn(0), S.gran_cassa, 1.0 if ff else 0.8)
        if ff: ev('martelo', Tn(4), S.gran_cassa, 0.6)
        for j in ((0, 2, 3, 4) if ff else (0, 3)): ev('bumbo', Tn(j), S.bumbo_metal, 1.0)
        for j in (2, 5) if not ff else (2, 4, 5): ev('caixa', Tn(j), S.caixa_pesada, 0.9 if j != 5 else 0.6)
        for j in range(6): ev('chimbal', Tn(j), S.chimbal, True, 0.22 if ff else 0.16, pan=0.3)
        for j in (range(6) if ff else (0, 2, 4)): ev('timpano', Tn(j), S.timpano, 38 if j % 2 == 0 else 45, 0.5 if j % 2 == 0 else 0.38)
        if n in (61, 69, 77, 85) or (ff and n % 2 == 1): ev('pratos', Tn(0), S.prato, 0.7 if n in (61, 77) else 0.4)
        if n in (61, 77): ev('fx', Tn(0), S.impacto, 0.8)
        sub = (38, 45)
        for j in range(6): ev('sub', Tn(j), S.nota_baixo, sub[j % 2], q(n) * 0.85, 1.0)
    else:                                               # o fim: martelos em cada mínima
        if n < NC:
            for j in (0, 2, 4):
                ev('bumbo', Tn(j), S.bumbo_metal, 1.0); ev('caixa', Tn(j), S.caixa_pesada, 0.9 if j == 0 else 0.7)
                ev('martelo', Tn(j), S.gran_cassa, 1.0 if j == 0 else 0.7); ev('timpano', Tn(j), S.timpano, 38, 0.6)
                ev('sub', Tn(j), S.nota_baixo, 38, q(n) * 1.8, 1.0)
            ev('timpano', Tn(5), S.timpano, 45, 0.45); ev('bumbo', Tn(5), S.bumbo_metal, 0.8)
            ev('pratos', Tn(0), S.prato, 0.9 if n == 93 else 0.45)
            if n == 93: ev('fx', Tn(0), S.impacto, 1.0)
        else:                                           # o último acorde
            ev('martelo', Tn(0), S.gran_cassa, 1.0); ev('timpano', Tn(0), S.timpano, 38, 1.0)
            ev('bumbo', Tn(0), S.bumbo_metal, 1.0); ev('caixa', Tn(0), S.caixa_pesada, 1.0)
            ev('pratos', Tn(0), S.prato, 1.0); ev('fx', Tn(0), S.impacto, 1.0)
            ev('sub', Tn(0), S.nota_baixo, 26, 3.0, 1.0)
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação, render e mix (uma faixa por vez)
def curva(pontos, geom=True):
    tt = np.arange(int(DUR * S.SR) + S.SR) / S.SR
    xs, ys = zip(*pontos)
    return (np.exp(np.interp(tt, xs, np.log(ys))) if geom else np.interp(tt, xs, ys)).astype(np.float32)
B8 = 8 * 6 * QI
CORTE = curva([(0, 280), (B8, 600), (2 * B8, 1400), (T_BUILD, 2500), (T_SILENCIO, 12000), (DUR, 12000)])
VOL_INTRO = curva([(0, 0.25), (B8, 0.45), (2 * B8, 0.65), (T_BUILD, 0.8), (T_SILENCIO, 1.0), (DUR, 1.0)], geom=False)
NA = int(DUR * S.SR) + S.SR
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        S.somar(x, fn(*args).astype(np.float32), t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    k = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
SIL = np.ones(NA, dtype=np.float32)
i0, i1 = int(T_SILENCIO * S.SR), int(T0[1] * S.SR)
SIL[i0:i0 + 300] = np.linspace(1, 0, 300); SIL[i0 + 300:i1] = 0
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, intro=False):
    global mix, envio
    x = np.asarray(x, dtype=np.float32); x = x * np.float32(ganho_ref(x, ref_db))
    if intro: x *= VOL_INTRO[:len(x), None]
    x *= SIL[:, None]; mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
entra(S.delay_pingpong(S.lp_var(S.hp(render('riff'), 150), CORTE, q=1.4), QI * 1.5, 0.35, corte=3000), -22, 0.4, True)
entra(S.lp_var(render('pad'), CORTE, q=0.9), -24, 0.6, True)
entra(S.hp(S.formante_aah(render('coroq')), 160), -25, 0.7, True)
entra(S.delay_pingpong(S.hp(render('tema'), 250), QI * 1.5, 0.35), -23, 0.5, True)
entra(S.lp(render('fx'), 9000), -25)
entra(S.hp(S.formante_aah(render('coro')), 110), -16, 0.9)
entra(render('metais'), -20, 0.45)
entra(S.hp(render('cordas'), 50), -22, 0.55)
entra(S.lp(render('pizz'), 3000), -22, 0.3)
entra(S.hp(render('sino'), 800), -27, 0.5)
entra(render('martelo'), -18, 0.4)
entra(render('timpano'), -20, 0.4)
x = render('sub'); entra(0.7 * S.lp(x, 200) + 0.35 * S.distorcao(x, 6, 2200, 60), -20); del x
entra(render('bumbo'), -17)
entra(render('caixa'), -19, 0.15)
entra(render('chimbal'), -29)
entra(render('pratos'), -25, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=4.5, escuro=5500, pre=0.04) * SIL[:, None], -19); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for nome, a, b in (('abertura 1–8', 0, B8), ('abertura 9–16', B8, 2 * B8), ('abertura 17–24', 2 * B8, T_BUILD),
                   ('build', T_BUILD, T_SILENCIO), ('SILÊNCIO', T_SILENCIO + 0.05, T0[1] - 0.02), ('O Fortuna c. 1–4', T0[1], T0[5]),
                   ('pp c. 5–28', T0[5], T0[29]), ('pp c. 29–60', T0[29], T0[61]), ('f c. 61–76', T0[61], T0[77]),
                   ('ff c. 77–92', T0[77], T0[93]), ('fim c. 93–101', T0[93], T_FIM)):
    print(f'  {nome:18s} {db(a, b):6.1f} dB')
