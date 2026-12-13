"""Os Tambores da Liberdade (v3): "Drums of Liberation" de One Piece (Kohei Tanaka; Gear 5) como trance sinistro.
A GRAVAÇÃO do anime é o corpo da faixa (dados/grav-138.wav: esticada 1,2× sem mudar a altura, 115,65 → 138,78 bpm;
grade de batidas medida: período 0,5188 s, fase 0,348 s; preparar.sh). Ela é quase só percussão, sem tom: o baixo, o
acid, o coro e o lead do trance são ORIGINAIS, em Ré frígio. Partitura lida (dados/partitura.pdf, arranjo de percussão
de Sam Man, 65 c.): dela vêm a forma da abertura — o coração sozinho "DUM-dum" (♪. + semicolcheia) crescendo de p a ff,
c. 1–8, e as quatro semínimas com tímpano, c. 9–12 — e as tercinas em uníssono do c. 37.
  c. 1–16 intro: o coração do anime quase inaudível, crescendo, e os sussurros (motor/fala.py) → silêncio
  c. 17–32 os tambores chegam (a gravação, do grande golpe em diante), o bumbo nascendo por baixo
  c. 33–64 DROP 1 (o groove da gravação + bumbo, baixo, acid, coro; lead na 2ª metade)
  c. 65–80 breakdown (o fim da gravação, o coração de novo, sussurros) → c. 81–88 build → silêncio
  c. 89–120 DROP 2 (tudo) → c. 121–132 fim: o coração sozinho sumindo.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
import fala as F
RNG = np.random.default_rng(1122)
ESTICA = 1.2; P0, FASE = 0.5188, 0.348                   # a grade da gravação original
B = P0 / ESTICA; C = 4 * B; BPM = 60 / B
def T(c, b=0.0): return c * C + b * B                    # compasso (de 0) e tempo → segundos
def TG(k): return (FASE + k * P0) / ESTICA               # batida k da gravação → segundos no arquivo esticado
INTRO, CHEGA, DROP1, BREAK, BUILD, DROP2, FIM, ACABA = 0, 16, 32, 64, 80, 88, 120, 132
DUR = T(ACABA) + 6.0
GRAV, sr = sf.read(str(AQUI / 'dados/grav-138.wav'), dtype='float32'); assert sr == S.SR
COR, _ = sf.read(str(AQUI / 'dados/coracao.wav'), dtype='float64'); COR = COR / np.abs(COR).max() * 0.9
COR_PICO = 24.608 - 24.35                                # o 1º golpe do coração dentro do recorte
def grav(k0, n):
    x = GRAV[int(TG(k0) * sr):int(TG(k0 + n) * sr)].copy(); f = int(0.008 * sr)
    x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; return x
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))

def bumbo_psy(vel=1.0):
    n = int(0.22 * S.SR); tt = np.arange(n) / S.SR
    x = np.sin(2 * np.pi * np.cumsum(50 + 280 * np.exp(-tt / 0.013)) / S.SR) * np.exp(-tt / 0.1)
    x += 0.5 * S.hp(RNG.standard_normal(n), 4000) * np.exp(-tt / 0.003)
    return np.tanh(3.0 * x) / np.tanh(3.0) * vel
def reese(m, dur, vel=1.0):
    n = int((dur + 0.3) * S.SR); f = S.mtof(m)
    x = S.serra(f * 0.993, n) + S.serra(f * 1.007, n) + 0.8 * S.seno(f / 2, n)
    tt = np.arange(n) / S.SR
    return S.lp(np.tanh(2.0 * x), 700) * np.minimum(1, tt / 0.8) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.1)) * vel

# ---------------------------------------------------------------- harmonia do trance (ciclo de 8 compassos, Ré frígio)
RAIZ = [38, 38, 39, 38, 38, 34, 39, 33]
ACORDE = {38: [2, 5, 9], 39: [3, 7, 10], 34: [10, 2, 5], 33: [9, 1, 4]}
def voicing(r, lo): return sorted(lo + (p - lo) % 12 for p in ACORDE[r])
RIFF = [0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 12, 0, 7, 0, 10, 12]
LEAD1 = [(0, 3, 69), (3, 1, 70), (4, 4, 69), (8, 3, 67), (11, 1, 65), (12, 4, 69), (16, 3, 70), (19, 1, 69),
         (20, 2, 65), (22, 2, 70), (24, 2, 67), (26, 2, 70), (28, 3, 69), (31, 1, 73)]
LEAD2 = [(0, 3, 74), (3, 1, 75), (4, 2, 74), (6, 2, 72), (8, 3, 70), (11, 1, 67), (12, 4, 74), (16, 2, 77), (18, 2, 75),
         (20, 2, 74), (22, 2, 70), (24, 2, 75), (26, 2, 79), (28, 3, 76), (31, 1, 73)]

# ---------------------------------------------------------------- a gravação
ev('grav_chega', T(CHEGA), grav, 70, 64)                 # do grande golpe (36,6 s) até o groove
for d in (DROP1, DROP2): ev('grav_drop', T(d), grav, 134, 128)      # o groove inteiro (69,8 → 136 s), com a risada
ev('grav_fim', T(BREAK), grav, 262, 36)                  # o fim da gravação, no breakdown
ev('grav_saida', T(FIM), grav, 230, 32)
# o coração do anime, um por compasso (partitura c. 1–8: sozinho, crescendo)
def coracao(g=1.0): return COR * g
for c in range(INTRO, 14): ev('coracao', T(c) - COR_PICO, coracao)
for c in (14, 15):                                       # partitura c. 9–12: quatro semínimas + tímpano
    for j in range(4):
        if c == 15 and j == 3: break
        ev('semin', T(c, j), S.gran_cassa, 0.5 + 0.07 * ((c - 14) * 4 + j))
        if j < 2: ev('semin', T(c, j), S.timpano, 38, 0.8)
for c in range(BREAK + 4, BUILD, 2): ev('coracao2', T(c) - COR_PICO, coracao)
for c in range(BUILD, BUILD + 4): ev('coracao2', T(c) - COR_PICO, coracao)
for c in (BUILD + 4, BUILD + 5):
    for h in (0, 2): ev('coracao2', T(c, h) - COR_PICO, coracao)
for j in range(4): ev('semin', T(BUILD + 6, j), S.gran_cassa, 0.7)
for q in range(6): ev('semin', T(BUILD + 7, q / 3), S.gran_cassa, 0.8 + 0.04 * q)      # as tercinas em uníssono (c. 37)
ev('semin', T(BUILD + 7, 2), S.gran_cassa, 1.0)
for c in range(FIM + 4, ACABA): ev('coracao3', T(c) - COR_PICO, coracao, 0.85 ** (c - FIM - 4))

# ---------------------------------------------------------------- os sussurros
QUEM = {'A': ('pm_alex', -0.35, 1.0), 'B': ('pm_santa', 0.35, 0.92)}
FALAS = [('A', 2, 0, 'Ei.', 0.95), ('B', 3, 2, 'O que foi, cara?', 1.05), ('A', 5, 0, 'Ei... cê tá escutando isso?', 1.05),
         ('B', 7, 2, 'Isso o quê?', 1.1), ('A', 8, 2, 'Os tambores.', 0.95), ('B', 9, 3, 'O quê? Cê tá louco?', 1.1),
         ('A', 11, 0, 'Sim, cara. Os tambores.', 1.0), ('A', 12, 2, 'Os tambores...', 0.85)]
for quem, c, b, txt, vel in FALAS:
    voz, pan, form = QUEM[quem]; t = T(c, b)
    ev('voz', t, lambda a=(txt, voz, vel, True, form): F.falar(*a), pan=pan, g=0.3 + 0.8 * (t - T(2)) / (T(12, 2) - T(2)))
ULT = [(v, f, pan, g, F.falar('Você está escutando os tambores da liberdade?', v, 0.95, True, f))
       for v, f, pan, g in (('pm_alex', 1.0, 0.0, 1.0), ('pm_santa', 0.92, 0.55, 0.8), ('pm_alex', 1.1, -0.55, 0.7), ('pm_santa', 0.85, 0.2, 0.6))]
for c in (15, BUILD + 7):
    for v, f, pan, g, x in ULT: ev('todos', T(c, 2.8) - len(x) / S.SR, lambda x=x: x, pan=pan, g=g)   # termina colado no silêncio
TAM = F.falar('Os tambores.', 'pm_alex', 0.95, True, 1.0)
for d in (DROP1, DROP2):
    for k, c in enumerate(range(d + 7, d + 32, 8)): ev('chop', T(c, 2), lambda: TAM, pan=0.4 * (-1) ** k)
for (c, b, txt, quem, g) in ((BREAK + 2, 0, 'Ei.', 'A', 0.5), (BREAK + 6, 0, 'Cê tá escutando?', 'B', 0.7), (BREAK + 10, 0, 'Os tambores.', 'A', 0.9),
                             (BREAK + 13, 0, 'Os tambores...', 'B', 1.0)):
    voz, pan, form = QUEM[quem]; ev('voz', T(c, b), lambda a=(txt, voz, 0.95, True, form): F.falar(*a), pan=pan, g=g)
LIB = F.falar('da liberdade.', 'pm_alex', 0.9, True, 1.0)
ev('todos', T(FIM + 2), lambda: LIB)

# ---------------------------------------------------------------- o trance
KICKS = []
def kick(t, v=1.0, faixa='bumbo'): ev(faixa, t, bumbo_psy, v); KICKS.append(t)
for m in (26, 38, 45): ev('drone', T(2), reese, m, T(15, 3) - T(2), 0.8)
for m in (26, 38): ev('drone2', T(CHEGA), reese, m, T(DROP1) - T(CHEGA) - B, 0.8)
ev('fx', T(12), S.subida, T(15, 3) - T(12), 0.9); ev('fx', T(CHEGA), S.impacto, 1.0); ev('pratos', T(CHEGA), S.prato, 0.8)
for c in range(CHEGA + 8, DROP1):                        # o bumbo nasce abafado por baixo dos tambores
    for j in range(4):
        if c == DROP1 - 1 and j == 3: break
        kick(T(c, j), 0.9, 'bumbo_nasce')
        if c >= CHEGA + 12: ev('baixo', T(c, j + 0.5), S.nota_baixo, 38, B / 2 * 0.7, 0.8)
ev('fx', T(DROP1 - 4), S.subida, 4 * C - B, 0.9); ev('fx', T(BUILD), S.subida, 8 * C - B, 1.0)
for c0, n in ((DROP1 - 2, 2), (BUILD + 4, 4)):           # rufo de caixa
    for q in range(n * 16):
        if q >= n * 16 - 4: break
        ev('caixa', T(c0, q / 4), S.caixa, 0.15 + 0.7 * q / (n * 16))
for d in (DROP1, DROP2):
    cheio = d == DROP2
    ev('fx', T(d), S.impacto, 1.0); ev('pratos', T(d), S.prato, 1.0); ev('fx', T(d + 16), S.impacto, 0.8); ev('pratos', T(d + 16), S.prato, 0.9)
    for c in range(d, d + 32):
        r = RAIZ[c % 8]; i_c = c - d; meio = i_c >= 16
        for j in range(4):
            tb = T(c, j); kick(tb)
            for q in (1, 2, 3): ev('baixo', tb + q * B / 4, S.nota_baixo, r, B / 4 * 0.75, 1.0 if q != 2 else 0.85)
            ev('aberto', tb + B / 2, S.chimbal, True, 0.55, pan=-0.15)
            if meio or cheio:
                for q in range(4): ev('chimbal', tb + q * B / 4, S.chimbal, False, 0.35 + (0.3 if q == 2 else 0), pan=0.25)
            if j % 2: ev('palma', tb, S.palma, 0.9)
            for q in range(4):
                i = j * 4 + q
                if i_c >= 4 or i % 2 == 0:
                    ev('acid', tb + q * B / 4, S.nota_acid, r + 12 + RIFF[i], B / 4 * 0.8, 0.9, i % 4 == 0, 900, pan=0.1 * (-1) ** i)
        if c % 4 == 3:
            for q, m in enumerate((50, 50, 47, 47, 45, 43, 41, 38)): ev('toms', T(c, 3 + q / 8), S.tom, m, 0.6 + 0.05 * q, pan=-0.5 + q / 7)
        for i_, m in enumerate(voicing(r, 57)): ev('coro', T(c), S.nota_coro, m, C * 0.97, 0.5, pan=(i_ - 1) * 0.5)
        if meio or cheio:
            for m in voicing(r, 62): ev('pad', T(c), S.nota_pad, m, C * 0.9, 0.45, 0.05, 0.4)
        if c % 8 == 0 and c > d: ev('pratos', T(c), S.prato, 0.7)
    frases = [(16, LEAD1), (24, LEAD2)] if not cheio else [(0, LEAD1), (8, LEAD2), (16, LEAD1), (24, LEAD2)]
    for c0, L in frases:
        for b, dd, m in L: ev('lead', T(d + c0, b), S.nota_lead, m, dd * B * 0.92, 0.8)
for c in range(BREAK, BUILD):                            # breakdown: os acordes parados
    r = RAIZ[c % 8]
    for m in voicing(r, 57) + [r]: ev('pad_b', T(c), S.nota_pad, m, C * 0.98, 0.5, 0.4, 1.2)
for c in range(BUILD, BUILD + 8):
    for m in voicing(38, 57) + [38]: ev('pad_b', T(c), S.nota_pad, m, C * 0.98, 0.5, 0.3, 0.6) if c < BUILD + 7 else None
ev('fx', T(BREAK), S.impacto, 0.8); ev('fx', T(FIM), S.impacto, 1.0); ev('pratos', T(FIM), S.prato, 1.0)
for m in (26, 38, 50, 57, 62): ev('fim', T(FIM), S.nota_pad, m, 6 * C, 0.6, 0.02, 4.0)
KICKS.sort()

# ---------------------------------------------------------------- render e mix
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA) / S.SR
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []): S.somar(x, np.asarray(fn(*args), dtype=np.float32), max(t0, 0), pan, g)
    return x
def curva(p, log=True):
    xs, ys = zip(*sorted(p)); return (np.exp(np.interp(TT, xs, np.log(ys))) if log else np.interp(TT, xs, ys)).astype(np.float32)
MIX = np.zeros((NA, 2), dtype=np.float32)
def poe(x, g): MIX[:] += x * g
SC = lambda x, p=0.75: S.sidechain(x, KICKS, p)
z = render('coracao')                                   # nasce abafado e longe, chega perto
z = S.lp_var(z, curva([(0, 110), (T(8), 500), (T(13), 4000), (T(16), 9000)]), q=0.7) * curva([(0, 0.06), (T(6), 0.25), (T(12), 0.7), (T(14), 1.0), (DUR, 1.0)])[:, None]
poe(z + 0.3 * S.reverb(z, 3.0, escuro=2500), 1.0)
z = render('coracao2'); poe(z + 0.35 * S.reverb(z, 3.0, escuro=3000), 0.9)
z = render('coracao3'); poe(z + 0.5 * S.reverb(z, 4.0, escuro=2500), 0.9)
z = render('semin'); poe(z + 0.3 * S.reverb(z, 2.5, escuro=3000), 0.6)
poe(S.lp_var(render('drone'), curva([(0, 150), (T(12), 300), (T(16), 1500)]), q=1.0) * curva([(0, 0.2), (T(15), 1.0), (DUR, 1.0)])[:, None], 0.2)
poe(S.lp(render('drone2'), 500), 0.2)
poe(render('grav_chega'), 2.8)
z = S.hp(render('grav_drop'), 110); poe(SC(z, 0.45), 1.7)
z = render('grav_fim'); poe(z + 0.5 * S.reverb(z, 4.0), 1.4)
z = render('grav_saida'); z = S.lp_var(z, curva([(0, 9000), (T(FIM), 9000), (T(FIM + 8), 300), (DUR, 300)]), q=0.7) * curva([(0, 1.0), (T(FIM), 1.0), (T(FIM + 8), 0.05), (DUR, 0.05)])[:, None]
poe(z, 1.5)
z = S.hp(render('voz'), 150); poe(z + 0.22 * S.reverb(z, 2.2, escuro=5000) + 0.12 * (S.delay_pingpong(z, B * 0.75, 0.35, 3) - z), 1.0)
z = S.hp(render('todos'), 150); poe(z + 0.4 * S.reverb(z, 3.5, escuro=6000) + 0.3 * (S.delay_pingpong(z, B * 0.75, 0.5, 5) - z), 0.6)
z = S.hp(render('chop'), 200); poe(z + 0.3 * S.reverb(z, 2.0) + 0.3 * (S.delay_pingpong(z, B * 0.75, 0.45, 4) - z), 1.0)
poe(render('caixa'), 0.22)
z = render('bumbo_nasce'); z = S.lp_var(z, curva([(0, 120), (T(CHEGA + 8), 120), (T(DROP1), 6000), (DUR, 6000)]), q=0.8) * curva([(0, 0.2), (T(CHEGA + 8), 0.2), (T(DROP1), 0.9), (DUR, 0.9)])[:, None]
poe(z, 1.0); poe(render('bumbo'), 1.0); poe(SC(render('baixo'), 0.9), 0.75)
z = render('toms'); poe(SC(z + 0.25 * S.reverb(z, 1.8, escuro=3000), 0.4), 0.5)
poe(render('chimbal'), 0.14); poe(render('aberto'), 0.2)
z = render('palma'); poe(z + 0.2 * S.reverb(z, 1.2), 0.35)
z = render('acid'); poe(SC(z + 0.2 * (S.delay_pingpong(z, B * 0.75, 0.4, 4) - z), 0.5), 0.28)
z = S.formante_aah(render('coro')); poe(SC(z + 0.5 * S.reverb(z, 3.0), 0.6), 0.3)
poe(SC(S.lp(render('pad'), 3500), 0.7), 0.28)
z = S.lp(render('pad_b'), 2500); poe(z + 0.5 * S.reverb(z, 4.0), 0.3)
z = render('lead'); poe(SC(z + 0.35 * S.reverb(z, 3.0) + 0.3 * (S.delay_pingpong(z, B * 0.75, 0.45, 5) - z), 0.45), 0.45)
poe(render('fx'), 0.35); z = render('pratos'); poe(z + 0.3 * S.reverb(z, 2.5), 0.3)
z = render('fim'); poe(z + 0.6 * S.reverb(z, 5.0), 0.3)
assert not EV, list(EV)
for c in (15, DROP1 - 1, BUILD + 7):                     # 1 tempo de silêncio antes de cada chegada
    i0, i1 = int(T(c, 3) * S.SR), int(T(c + 1) * S.SR)
    MIX[i0:i1] *= np.clip(1 - np.linspace(0, 1, i1 - i0) / 0.3, 0, 1)[:, None] ** 2
x = S.master(MIX); x[-S.SR * 3:] *= np.linspace(1, 0, S.SR * 3)[:, None]
def db(a, b):
    s = x[int(a * S.SR):int(b * S.SR)]; return 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
print(f'{DUR:.0f} s ({DUR / 60:.1f} min), {BPM:.1f} bpm')
for nome, a, b in (('intro 1-4', 0, 4), ('intro 9-12', 8, 12), ('sussurro de todos', 13, 15.7), ('chegam', 16, 24), ('bumbo nasce', 24, 31.7),
                   ('DROP 1a', 32, 48), ('DROP 1b', 48, 64), ('breakdown', 64, 80), ('build', 80, 87.7), ('DROP 2', 88, 120), ('fim', 120, 132)):
    print(f'  {int(T(a) // 60)}:{T(a) % 60:04.1f}  {nome:18s} {db(T(a), T(b)):6.1f} dB')
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
