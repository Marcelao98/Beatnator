"""Dies Irae v3 (Verdi, Messa da Requiem) — o REMIX (A Beat of Hope).
v1 (hard techno) e v2 (industrial) recusadas. O pedido dele: "não começa com a batida… um remix de leve, vai levando até
o início da música, tipo um crescendo em eletrônica; aí para. Aí vem o silêncio e começa o fim do mundo."
  1. abertura: remix eletrônico leve em crescendo, feito do material do Dies irae (as escalas do c. 3–4 como riff num
     pluck filtrado, acordes de coro "aah", o tema dos c. 5–8 num pluck); filtro abrindo, batida entrando aos poucos,
     rufo + riser.
  2. para. 1 compasso de silêncio.
  3. o fim do mundo: o Dies irae do Verdi FIEL, c. 1–91 na ordem dele, orquestra sintetizada (cordas, metais, coro,
     tímpano, gran cassa) a partir do coro + redução de piano, com uma bateria pesada por cima que segue o Verdi:
     explode nos martelos, corre nas escalas, meio-tempo no "Solvet saeclum", some no p/pp e vira coração no "Quantus
     tremor".
♩ = 160 (rall. no c. 44).  Uso: python arranjo_v3.py <saida.wav>"""
import pathlib, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor')); sys.path.insert(0, str(AQUI))
import sinte as S
import partitura as PT

BPM = 160.0
TEMPO = 60 / BPM
COMP = 4 * TEMPO
RALL = {44: 1.35}

# ---------------------------------------------------------------- 1. a abertura (compassos de 4 tempos)
# fonte da harmonia/riff: o loop dos c. 3–4; o tema: c. 5–8
N_INTRO = 32
T_SILENCIO = N_INTRO * COMP
T_VERDI = T_SILENCIO + COMP                              # 1 compasso inteiro de silêncio
# o Verdi: início de cada compasso (com o rall.)
T_COMP, t = {}, T_VERDI
for n in range(1, 92):
    T_COMP[n] = t; t += 4 * TEMPO * RALL.get(n, 1.0)
T_FIM = t
DUR = T_FIM + 7.0
BT = lambda n: TEMPO * RALL.get(n, 1.0)
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); o Verdi entra em {int(T_VERDI // 60)}:{T_VERDI % 60:04.1f}', flush=True)

EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))

for k in range(N_INTRO):
    t0 = k * COMP; src = 3 + k % 2; fase = k // 8      # 4 fases de 8 compassos
    for tn, d, m in PT.rapidas(src):                    # o riff: as escalas num pluck
        ev('riff', t0 + tn * TEMPO, S.nota_pluck, m - 12, 0.75, 0.16 + 0.03 * fase, pan=0.3 if int(tn * 4) % 2 else -0.3)
    for h in (0, 1):
        for m in PT.voicing(PT.HARM[(src, h)][0]):
            ev('pad', t0 + h * 2 * TEMPO, S.nota_pad, m, 2 * TEMPO, 0.45, 0.6, 1.2)
        if fase >= 1:                                   # acordes de coro "aah"
            for j, m in enumerate(PT.voicing(PT.HARM[(src, h)][0], 60)):
                ev('coroq', t0 + h * 2 * TEMPO, S.nota_coro, m, 2 * TEMPO, 0.5, pan=(j - 1) * 0.45)
        if fase >= 2:                                   # sub
            mb = 31 + (PT.HARM[(src, h)][1] - 31) % 12
            for q in range(4): ev('sub', t0 + (h * 2 + q * 0.5 + 0.5 * (q % 2 == 0) * 0) * TEMPO, S.nota_baixo, mb + 12, TEMPO * 0.45, 0.9)
    if fase >= 2:                                       # o tema do Dies irae num pluck (c. 5–8)
        sb = 5 + k % 4
        for c, tn, d, m in PT.TEMA:
            if c == sb: ev('tema', t0 + tn * TEMPO, S.nota_pluck, m, 0.7, 0.35, pan=0.1)
    # batida entrando aos poucos: nada -> bumbo no 1 e 3 -> + chimbal -> bumbo em todo tempo + rufo
    for b in range(4):
        tb = t0 + b * TEMPO
        if fase >= 1 and b in (0, 2): ev('bumbo', tb, S.bumbo_metal, 0.6 + 0.1 * fase)
        if fase == 3 and k >= 28 and b in (1, 3): ev('bumbo', tb, S.bumbo_metal, 0.8)
        if fase >= 2: ev('chimbal', tb + TEMPO / 2, S.chimbal, False, 0.3, pan=0.3)
        if fase >= 2 and b in (1, 3): ev('caixa', tb, S.caixa_pesada, 0.35 + 0.1 * (fase - 2))
T_BUILD = 24 * COMP
tb = T_BUILD
while tb < T_SILENCIO - 0.01:                           # rufo acelerando
    fr = (tb - T_BUILD) / (T_SILENCIO - T_BUILD)
    ev('caixa', tb, S.caixa_pesada, 0.1 + 0.55 * fr ** 1.5)
    tb += TEMPO / (1 if fr < 0.25 else 2 if fr < 0.5 else 4 if fr < 0.8 else 8)
ev('fx', T_BUILD, S.subida, T_SILENCIO - T_BUILD, 0.25)
for k in (8, 16, 24): ev('pratos', k * COMP, S.prato, 0.3)

# ---------------------------------------------------------------- 3. o Verdi, fiel
NIVEL = {'ff': 1.0, 'f': 0.8, 'p': 0.42, 'pp': 0.3}
MARCAS = sorted((c + f, v) for c, f, p, v in PT.D['marcas'] if v in NIVEL)
def din(n, t=0.0):
    v = [NIVEL[x] for c, x in MARCAS if c <= n + t / 4 + 0.05]
    return v[-1] if v else 1.0

# tutti só nos martelos do Verdi (c. 1–2, 11–12) e nos acordes batidos dos c. 40–43 (os acordes do pp não!)
MARTELOS = {n: PT.martelos(n) for n in range(1, 92) if PT.e_martelo(n) or 40 <= n <= 43}
for n in range(1, 92):
    t0, bt = T_COMP[n], BT(n)
    T = lambda tn: t0 + tn * bt
    marts = dict((round(tn, 3), ms) for tn, ms in MARTELOS.get(n, []))
    # piano -> orquestra
    for mao in ('Piano D', 'Piano E'):
        for c, tn, d, ms, l, ex in PT.P[mao]:
            if c != n: continue
            v = din(n, tn)
            if ex.get('trem'):                          # trêmulo -> cordas em semicolcheias
                passo = 0.5 if ex['trem'] == 1 else 0.25; alt = ex.get('alt') or ms; k = 0
                while k * passo < d - 1e-6:
                    for m in (ms if k % 2 == 0 else alt):
                        ev('cordas', T(tn + k * passo), S.nota_arco, m, passo * bt * 0.9, 0.5 * v, pan=0.35 if m >= 60 else -0.35)
                    k += 1
            elif d <= 0.5 + 1e-6 and len(ms) < 3:      # escalas e arpejos -> violinos (e cellos na mão esquerda)
                for m in ms:
                    ev('violinos', T(tn), S.nota_arco, m, d * bt * 0.95, 0.6 * v, pan=0.3 if mao == 'Piano D' else -0.3)
                    if mao == 'Piano D' and v >= 0.8: ev('violinos', T(tn), S.nota_arco, m - 12, d * bt * 0.95, 0.35 * v, pan=-0.1)
            elif round(tn, 3) in marts:                 # martelo -> tutti (os metais aqui; o resto abaixo)
                for m in ms: ev('metais', T(tn), S.nota_metais, m, bt * 0.8, 1.0, pan=(m % 7 - 3) * 0.12)
            else:                                       # acordes e notas longas -> metais no forte, cordas no piano
                for m in ms:
                    if v >= 0.8: ev('metais', T(tn), S.nota_metais, m, d * bt * 0.92, 0.75 * v, pan=(m % 7 - 3) * 0.12)
                    ev('cordas', T(tn), S.nota_arco, m, d * bt * 0.95, 0.45 * v, pan=0.35 if m >= 60 else -0.35)
    for tn, ms in MARTELOS.get(n, []):
        ev('martelo', T(tn), S.nota_martelo, ms, 1.0 if max(ms) > 60 else 0.85, bt * 0.9)
        ev('timpano', T(tn), S.timpano, 43, 1.0)
    if PT.e_martelo(n):
        for b in (1, 3): ev('martelo', T(b), S.gran_cassa, 1.0)
    for vz, pan, g in (('Soprano', 0.15, 1.0), ('Alto', -0.35, 0.85), ('Tenor', 0.35, 0.85), ('Bass', -0.1, 1.0)):
        for c, tn, d, m in PT.CORO[vz]:
            if c == n: ev('coro', T(tn), S.nota_coro, m, d * bt * 0.97, g * din(n, tn), pan=pan)

# ---------------------------------------------------------------- a bateria por cima, seguindo o Verdi
def papel(n):
    if PT.e_martelo(n): return 'martelo'
    if n in (3, 4, 9, 13, 14, 19, 31, 32, 33, 34, 35, 36, 37, 38): return 'rock'
    if n in (10, 20): return 'virada'
    if 5 <= n <= 8 or 15 <= n <= 18 or 46 <= n <= 53: return 'pesado'
    if 21 <= n <= 30: return 'meio'
    if 39 <= n <= 43: return 'golpes'
    if n == 44: return 'tons'
    if n == 45: return 'rufo'
    if 74 <= n <= 88: return 'coracao'
    return None
def baixo_rock(n, t0, bt, passo):                       # o baixo que cola na bateria (fundamental por meio compasso)
    for h in (0, 1):
        mb = 31 + (PT.HARM[(n, h)][1] - 31) % 12
        k = 0
        while k * passo < 2 - 1e-6:
            ev('sub', t0 + (h * 2 + k * passo) * bt, S.nota_baixo, mb + 12, passo * bt * 0.85, 1.0 if k % 2 == 0 else 0.8); k += 1
for n in range(1, 92):
    t0, bt, p = T_COMP[n], BT(n), papel(n)
    T = lambda tn: t0 + tn * bt
    if p == 'martelo':
        for tn, ms in MARTELOS[n]:
            ev('bumbo', T(tn), S.bumbo_metal, 1.0); ev('caixa', T(tn), S.caixa_pesada, 0.9); ev('pratos', T(tn), S.prato, 0.7)
    elif p in ('rock', 'virada'):
        for b in (0, 2, 2.5): ev('bumbo', T(b), S.bumbo_metal, 1.0)
        for b in (1, 3) if p == 'rock' else (1,): ev('caixa', T(b), S.caixa_pesada, 0.85)
        for k in range(8 if p == 'rock' else 4): ev('chimbal', T(k / 2), S.chimbal, True, 0.2 if k % 2 == 0 else 0.13, pan=0.3)
        if p == 'virada':
            for k in range(8): ev('caixa', T(2 + k / 4), S.tom, 52 - 2 * k, 0.8)
        if n in (3, 13, 31, 33, 35, 37): ev('pratos', T(0), S.prato, 0.55)
        baixo_rock(n, t0, bt, 0.5)
    elif p == 'pesado':
        for b in (0, 0.5, 1.5, 2, 2.5, 3.5): ev('bumbo', T(b), S.bumbo_metal, 1.0 if b in (0, 2) else 0.8)
        for b in (1, 3): ev('caixa', T(b), S.caixa_pesada, 1.0)
        for b in range(4): ev('chimbal', T(b), S.chimbal, True, 0.28, pan=-0.3)
        ev('pratos', T(0), S.prato, 0.6)
        baixo_rock(n, t0, bt, 0.5)
    elif p == 'meio':                                   # meio-tempo: caixa só no 3
        for b in (0, 0.75, 1.5): ev('bumbo', T(b), S.bumbo_metal, 1.0)
        ev('caixa', T(2), S.caixa_pesada, 1.0)
        for b in range(4): ev('chimbal', T(b), S.chimbal, True, 0.22, pan=0.3)
        if n in (21, 25, 29): ev('pratos', T(0), S.prato, 0.5)
        baixo_rock(n, t0, bt, 1.0)
    elif p == 'golpes':                                 # c. 39–43: um golpe por acorde
        for b in range(4):
            ev('bumbo', T(b), S.bumbo_metal, 1.0); ev('caixa', T(b), S.caixa_pesada, 0.7 + 0.2 * (b == 0))
        ev('pratos', T(0), S.prato, 0.5); baixo_rock(n, t0, bt, 1.0)
    elif p == 'tons':                                   # o rall.: virada de tons descendo
        for b in range(4):
            ev('caixa', T(b), S.tom, 50 - 4 * b, 0.9); ev('caixa', T(b + 0.5), S.tom, 48 - 4 * b, 0.7)
            ev('bumbo', T(b), S.bumbo_metal, 0.9)
    elif p == 'rufo':                                   # c. 45: a escala subindo; rufo até o ff
        for k in range(16): ev('caixa', T(k / 4), S.caixa_pesada, 0.2 + 0.6 * (k / 16) ** 1.5)
        ev('fx', T(0), S.subida, 4 * bt, 0.2)
    elif p == 'coracao':                                # o pulso pp: um coração batendo, que cresce até o Mi bemol
        v = 0.25 + 0.45 * (n - 74) / 14
        for b in (0, 2) if n < 82 else range(4):
            ev('bumbo', T(b), S.bumbo_metal, v); ev('bumbo', T(b + 0.3), S.bumbo_metal, v * 0.55)
ev('fx', T_VERDI, S.impacto, 1.0)
ev('pratos', T_COMP[46], S.prato, 0.8); ev('fx', T_COMP[46], S.impacto, 0.7)
ev('timpano', T_COMP[89], S.timpano, 39, 0.5)
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- automação da abertura
def curva(pontos, geom=True):
    tt = np.arange(int(DUR * S.SR) + S.SR) / S.SR
    xs, ys = zip(*pontos)
    return (np.exp(np.interp(tt, xs, np.log(ys))) if geom else np.interp(tt, xs, ys)).astype(np.float32)
CORTE = curva([(0, 280), (8 * COMP, 600), (16 * COMP, 1400), (T_BUILD, 2500), (T_SILENCIO, 12000), (DUR, 12000)])
VOL_INTRO = curva([(0, 0.25), (8 * COMP, 0.45), (16 * COMP, 0.65), (T_BUILD, 0.8), (T_SILENCIO, 1.0), (DUR, 1.0)], geom=False)

# ---------------------------------------------------------------- render + mix, uma faixa por vez
NA = int(DUR * S.SR) + S.SR
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        S.somar(x, fn(*args).astype(np.float32), t0, pan, g)
    return x
def ganho_ref(x, ref_db):
    q = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + q] ** 2) for i in range(0, len(x), q)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12)
# o silêncio: corta tudo (até a reverb) do fim da abertura até o primeiro martelo
SIL = np.ones(NA, dtype=np.float32)
i0, i1 = int(T_SILENCIO * S.SR), int(T_VERDI * S.SR)
SIL[i0:i0 + 300] = np.linspace(1, 0, 300); SIL[i0 + 300:i1] = 0
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0, intro=False):
    """intro=True: faixa da abertura (passa pelo crescendo de volume)"""
    global mix, envio
    x = np.asarray(x, dtype=np.float32)
    x = x * np.float32(ganho_ref(x, ref_db))
    if intro: x *= VOL_INTRO[:len(x), None]
    x *= SIL[:, None]; mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
# abertura
entra(S.delay_pingpong(S.lp_var(S.hp(render('riff'), 150), CORTE, q=1.4), TEMPO * 3 / 4, 0.4, corte=3000), -22, 0.4, True)
entra(S.lp_var(render('pad'), CORTE, q=0.9), -24, 0.6, True)
entra(S.hp(S.formante_aah(render('coroq')), 160), -25, 0.7, True)
entra(S.delay_pingpong(S.hp(render('tema'), 250), TEMPO * 3 / 4, 0.35), -23, 0.5, True)
entra(S.lp(render('fx'), 9000), -25)
# a orquestra do Verdi
entra(S.hp(S.formante_aah(render('coro')), 110), -17, 0.9)
entra(S.hp(render('violinos'), 150), -20, 0.45)
entra(S.hp(render('cordas'), 80), -21, 0.55)
entra(render('metais'), -19, 0.45)
entra(render('martelo'), -16, 0.5)
entra(render('timpano'), -20, 0.4)
# a bateria e o baixo (abertura + Verdi)
x = render('sub'); entra(0.7 * S.lp(x, 200) + 0.35 * S.distorcao(x, 6, 2200, 60), -19); del x
entra(render('bumbo'), -16)
entra(render('caixa'), -18, 0.15)
entra(render('chimbal'), -28)
entra(render('pratos'), -25, 0.2)
print('sala…', flush=True)
entra(S.reverb(envio, seg=4.0, escuro=5500, pre=0.04) * SIL[:, None], -19); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12)
for nome, a, b in (('abertura 1–8', 0, 8 * COMP), ('abertura 9–16', 8 * COMP, 16 * COMP), ('abertura 17–24', 16 * COMP, T_BUILD),
                   ('build', T_BUILD, T_SILENCIO), ('SILÊNCIO', T_SILENCIO + 0.05, T_VERDI - 0.02),
                   ('Verdi c. 1–20', T_VERDI, T_COMP[21]), ('c. 21–45', T_COMP[21], T_COMP[46]), ('c. 46–53 ff', T_COMP[46], T_COMP[54]),
                   ('c. 54–73 p/pp', T_COMP[54], T_COMP[74]), ('c. 74–91 tremor', T_COMP[74], T_FIM)):
    print(f'  {nome:18s} {db(a, b):6.1f} dB')
