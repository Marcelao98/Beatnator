"""Dies Irae v2 (Verdi, Messa da Requiem) como INDUSTRIAL / DARKSYNTH com alma de metal e punk (A Beat of Hope).
A v1 (hard techno 4/4) foi recusada: "não é dance, não é música pra fritar. É música PESADA. Punk, é o fim do mundo."
Aqui é banda, não pista: 160 bpm (o andamento do Verdi), bateria de metal (punk, skank, meio-tempo), "guitarras" de
synth distorcidas num amp, e a história é a do fim do mundo:
  fúria (c. 1–20)  -> martelos = golpes da banda inteira com silêncio entre eles; escalas = shred; "Dies irae" =
                      tremolo picking (black metal) + chug em Sol + o coro gigante
  peso (c. 21–53)   -> "Solvet saeclum" em meio-tempo esmagador; a sequência cromática; os acordes batidos com o rall.
                      do c. 44; a escala de Sol subindo (c. 45) e o Dies irae em ff (c. 46–53)
  o tremor (c. 54–61, 74–88) -> pp: cordas tremendo, coro sussurrando, um coração batendo que acelera
  o fim (c. 1–12 de novo) -> o Dies irae volta como apocalipse; o último acorde desacelera e morre (fita parando)
1 compasso da partitura = 1 compasso; semínima = 1 tempo.  Uso: python arranjo_v2.py <saida.wav>"""
import pathlib, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor')); sys.path.insert(0, str(AQUI))
import sinte as S
import partitura as PT

BPM = 160.0
TEMPO = 60 / BPM
RALL = {44: 1.35}                                       # o rall. do c. 44 (a tempo no 45)

# ---------------------------------------------------------------- a forma
# m=martelos (golpe da banda inteira + gran cassa)  a=escalas (shred)  A=escalas ou o loop do c. 3
# G=chug (palm mute em colcheias, fundamental da harmonia)  W=power chords abertos soando  T=tremolo picking do tema
# l=o tema no solo, 8ª acima  c=coro  e=cordas (trêmulos)  u=pulso (c. 74–88)  z=drone grave  b=baixo
# bateria: D=punk  S=skank (frenético)  H=meio-tempo  K=coração  R=rufo crescendo  X=golpes de metal  C=prato na entrada
FORMA = [
    ('martelos',        [1, 2],                      'm'),
    ('escalas',         [3, 4],                      'aGbDC'),
    ('dies irae',       [5, 6, 7, 8, 9, 10],         'cTGbSCa'),
    ('martelos',        [11, 12],                    'm'),
    ('escalas',         [13, 14],                    'aGbDC'),
    ('dies irae',       [15, 16, 17, 18, 19, 20],    'cTGblSCaX'),
    ('solvet saeclum',  list(range(21, 29)),         'cWbHCaX'),
    ('sequência',       list(range(29, 39)),         'caGbDC'),
    ('dies irae, dies illa', list(range(39, 45)),    'cGbDCX'),
    ('shred',           [45],                        'aD'),
    ('dies irae ff',    list(range(46, 54)),         'cTGbSCaeX'),
    ('tremor',          list(range(54, 62)),         'cez'),
    ('quantus tremor',  list(range(74, 82)),         'cuzK'),
    ('quantus tremor',  list(range(82, 89)),         'cuezKR'),
    ('o fim',           [1, 2],                      'm'),
    ('o fim',           [3, 4],                      'aGbSC'),
    ('o fim',           [5, 6, 7, 8, 9, 10],         'cTGblSCaX'),
    ('o fim',           [11, 12],                    'm'),
]
CAUDA = 6 * TEMPO * 4                                   # o último acorde + a fita parando

# tempo de cada compasso (com o rall.)
INST, t = [], 0.0
for si, (sec, cs, fl) in enumerate(FORMA):
    for i, n in enumerate(cs):
        bt = TEMPO * RALL.get(n, 1.0)
        seguidos = 1
        while i + seguidos < len(cs) and cs[i + seguidos] == n + seguidos: seguidos += 1
        INST.append(dict(si=si, sec=sec, fl=fl, n=n, t0=t, bt=bt, i=i, tot=len(cs), lim=seguidos * 4)); t += 4 * bt
T_FINAL = t
DUR = T_FINAL + CAUDA + 2
INI = [min(x['t0'] for x in INST if x['si'] == si) for si in range(len(FORMA))]
FIM = [max(x['t0'] + 4 * x['bt'] for x in INST if x['si'] == si) for si in range(len(FORMA))]
print(f'{DUR:.0f} s ({DUR / 60:.1f} min)', flush=True)
for (sec, cs, fl), i in zip(FORMA, INI): print(f'  {int(i // 60)}:{i % 60:04.1f} {sec}')
T_VOLTA = INI[14]                                       # "o fim": o Dies irae volta depois do tremor

NIVEL = {'ff': 1.0, 'f': 0.85, 'p': 0.5, 'pp': 0.38}
MARCAS = sorted((c + f, v) for c, f, p, v in PT.D['marcas'] if v in NIVEL and p in ('Soprano', 'Bass'))
def din(n):
    v = [NIVEL[x] for c, x in MARCAS if c <= n + 0.5]
    return v[-1] if v else 1.0
def guit(pc): return 40 + (pc - 4) % 12                 # fundamental na região da guitarra (Mi 2 .. Ré# 3)

# ---------------------------------------------------------------- eventos
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
def dobra(faixa, t0, fn, *args, g=1.0):
    """guitarra gravada duas vezes, uma de cada lado (a 2ª um pouco atrasada): o 'muro' de guitarras"""
    ev(faixa, t0, fn, *args, pan=-0.75, g=g); ev(faixa, t0 + 0.009, fn, *args, pan=0.75, g=g)

for X in INST:
    fl, n, t0, bt, i, tot = X['fl'], X['n'], X['t0'], X['bt'], X['i'], X['tot']
    T = lambda tn: t0 + tn * bt
    corta = lambda tn, d: max(0.05, min(d, X['lim'] - tn))
    furia = 'S' in fl
    # martelos: a banda inteira bate junto e cala entre os golpes
    if 'm' in fl:
        for tn, ms in PT.martelos(n):
            alto = max(ms) > 60
            ev('martelo', T(tn), S.nota_martelo, ms, 1.0 if alto else 0.85, bt * 0.9)
            dobra('guitarra', T(tn), S.nota_guitarra, guit(min(ms) % 12), bt * 0.85, 1.0)
            ev('baixo', T(tn), S.nota_baixo, 28 + (min(ms) - 28) % 12, bt * 0.85, 1.0)
            ev('bumbo', T(tn), S.bumbo_metal, 1.0); ev('caixa', T(tn), S.caixa_pesada, 0.9 if alto else 0.6)
            ev('pratos', T(tn), S.prato, 0.7 if alto else 0.4)
        if PT.e_martelo(n):
            for b in (1, 3): ev('martelo', T(b), S.gran_cassa, 1.0)
    # escalas -> shred (uma voz + a 8ª de baixo mais fraca)
    esc = PT.rapidas(n)
    if not esc and 'A' in fl: esc = PT.rapidas(3)
    if 'a' in fl or 'A' in fl:
        for tn, d, m in esc:
            ev('solo', T(tn), S.nota_solo, m - 12, d * bt * 0.9, 1.0, False, pan=0.2)
            ev('solo', T(tn), S.nota_solo, m - 24, d * bt * 0.9, 0.5, False, pan=-0.2)
    # harmonia por meio compasso
    for h in (0, 1):
        pcs, baixo = PT.HARM[(n, h)]
        r = guit(baixo)
        if 'G' in fl:                                     # chug em colcheias; a 1ª de cada meio compasso aberta
            for k in range(4):
                dobra('guitarra', T(h * 2 + k / 2), S.nota_guitarra, r, bt * (0.48 if k == 0 else 0.42), 1.0 if k == 0 else 0.85, k > 0)
        if 'W' in fl:
            dobra('guitarra', T(h * 2), S.nota_guitarra, r, 2 * bt * 0.97, 1.0)
        if 'b' in fl:
            mb = 28 + (baixo - 28) % 12                   # Mi 1 .. Ré# 2
            for k in range(4 if not furia else 8):
                passo = 0.5 if not furia else 0.25
                ev('baixo', T(h * 2 + k * passo), S.nota_baixo, mb + 12, bt * passo * 0.9, 1.0 if k % 2 == 0 else 0.8)
        if 'z' in fl:
            ev('drone', T(h * 2), S.nota_pad, 36 + (baixo - 36) % 12, 2 * bt, 0.6, 0.4, 0.8)
    # o tema em tremolo picking (semicolcheias), dobrado; e no solo, 8ª acima
    if 'T' in fl or 'l' in fl:
        for c, tn, d, m in PT.TEMA:
            if c != n: continue
            d = corta(tn, d)
            if 'T' in fl:
                k = 0
                while k * 0.25 < d - 1e-6:
                    dobra('trem', T(tn + k * 0.25), S.nota_solo, m - 12, bt * 0.23, 0.95 if k == 0 else 0.75, False)
                    k += 1
            if 'l' in fl:
                ev('solo', T(tn), S.nota_solo, m, d * bt * 0.95, 0.8, True, pan=0.0)
    if 'c' in fl:
        for v, pan, g in (('Soprano', 0.15, 1.0), ('Alto', -0.35, 0.85), ('Tenor', 0.35, 0.85), ('Bass', -0.1, 1.0)):
            for c, tn, d, m in PT.CORO[v]:
                if c == n:
                    ev('coro', T(tn), S.nota_coro, m, corta(tn, d) * bt * 0.97, g * din(n), pan=pan)
                    if v == 'Bass': ev('coro', T(tn), S.nota_coro, m - 12, corta(tn, d) * bt * 0.97, 0.6 * din(n), pan=0.0)
    if 'e' in fl:
        for tn, d, m in PT.tremulos(n):
            ev('arco', T(tn), S.nota_arco, m, corta(tn, d) * bt * 0.92, 0.35, pan=0.35 if m >= 60 else -0.35)
    if 'u' in fl:
        for c, tn, d, ms, l, ex in PT.P['Piano D']:
            if c == n:
                for m in ms: ev('pulso', T(tn), S.nota_pluck, m, 0.6, 0.3, pan=0.3 if m >= 65 else -0.3)
    # bateria
    if 'C' in fl and i == 0: ev('pratos', T(0), S.prato, 0.8)
    if 'D' in fl:                                         # punk: bumbo no 1, 3 e "e" do 3; caixa no 2 e 4; prato-condução em colcheias
        for b in (0, 2, 2.5): ev('bumbo', T(b), S.bumbo_metal, 1.0)
        for b in (1, 3): ev('caixa', T(b), S.caixa_pesada, 0.9)
        for k in range(8): ev('chimbal', T(k / 2), S.chimbal, True, 0.22 if k % 2 == 0 else 0.15, pan=0.3)
    if 'S' in fl:                                         # skank: bumbo em cada tempo, caixa em cada contratempo
        for b in range(4):
            ev('bumbo', T(b), S.bumbo_metal, 1.0); ev('caixa', T(b + 0.5), S.caixa_pesada, 0.8)
            ev('chimbal', T(b), S.chimbal, True, 0.25, pan=0.3)
        if i % 2 == 0: ev('pratos', T(0), S.prato, 0.45)
    if 'H' in fl:                                         # meio-tempo esmagador: caixa só no 3, bumbo sincopado
        for b in (0, 0.75, 1.5, 3.5): ev('bumbo', T(b), S.bumbo_metal, 1.0)
        ev('caixa', T(2), S.caixa_pesada, 1.0)
        for b in range(4): ev('chimbal', T(b), S.chimbal, True, 0.3, pan=-0.3)
    if 'K' in fl:                                         # coração (tum-tum) que aperta: a cada 2 tempos, depois a cada tempo
        v = 0.3 + 0.5 * i / tot
        for b in ((0, 2) if i < tot // 2 and 'R' not in fl else (0, 1, 2, 3)):
            ev('bumbo', T(b), S.bumbo_metal, v); ev('bumbo', T(b + 0.3), S.bumbo_metal, v * 0.6)
    if 'X' in fl:
        for b in ((1.5, 3.75) if i % 2 else (3.5,)): ev('metal', T(b), S.metal_golpe, 0.8, 380 + 40 * (i % 3), pan=0.4 if i % 2 else -0.4)
    if 'R' in fl:                                         # rufo de caixa + tons crescendo (a última barra é a virada)
        fr0, fr1 = i / tot, (i + 1) / tot
        passo = 0.5 if fr0 < 0.4 else 0.25 if fr0 < 0.75 else 0.125
        k = 0
        while k * passo < 4 - 1e-6:
            fr = fr0 + (fr1 - fr0) * k * passo / 4
            if i == tot - 1 and k * passo >= 2: ev('caixa', T(k * passo), S.tom, 50 - int(k * passo * 3), 0.9)
            else: ev('caixa', T(k * passo), S.caixa_pesada, 0.12 + 0.6 * fr ** 2)
            k += 1

# o último acorde: tudo junto em Sol menor, segurando, e a fita para
tf = T_FINAL
for m in (43, 50, 55, 58, 62, 67): ev('coro', tf, S.nota_coro, m, CAUDA * 0.7, 0.9, pan=(m % 5 - 2) * 0.2)
dobra('guitarra', tf, S.nota_guitarra, guit(7), CAUDA * 0.8, 1.0)
ev('baixo', tf, S.nota_baixo, 31, CAUDA * 0.8, 1.0)
ev('martelo', tf, S.nota_martelo, [43, 55, 58, 62, 67], 1.0, CAUDA * 0.5); ev('martelo', tf, S.gran_cassa, 1.0)
ev('bumbo', tf, S.bumbo_metal, 1.0); ev('caixa', tf, S.caixa_pesada, 1.0); ev('pratos', tf, S.prato, 1.0)
ev('fx', tf, S.impacto, 1.0)
ev('fx', T_VOLTA - 2 * 4 * TEMPO, S.subida, 2 * 4 * TEMPO, 0.25)      # o ar sendo sugado antes da volta
ev('fx', T_VOLTA, S.impacto, 1.0)
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

# ---------------------------------------------------------------- render + mix, uma faixa por vez
NA = int(DUR * S.SR) + S.SR
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        S.somar(x, fn(*args).astype(np.float32), t0, pan, g)
    return x
def norm(x, ref_db):
    q = int(0.1 * S.SR); en = np.array([np.mean(x[i:i + q] ** 2) for i in range(0, len(x), q)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return (x * (10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12))).astype(np.float32)
# silêncio de 1 tempo antes da volta (o fôlego antes do fim)
SILENCIO = np.ones(NA, dtype=np.float32)
i0, i1 = int((T_VOLTA - TEMPO) * S.SR), int(T_VOLTA * S.SR)
SILENCIO[i0:i0 + 400] = np.linspace(1, 0, 400); SILENCIO[i0 + 400:i1] = 0
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = norm(np.asarray(x, dtype=np.float32) * SILENCIO[:, None], ref_db); mix += x
    if rev: envio += rev * x
print('faixas…', flush=True)
entra(S.distorcao(render('guitarra'), 30, 4800), -15, 0.08)
entra(S.distorcao(render('trem'), 22, 5200, 150), -21, 0.15)
entra(S.delay_pingpong(S.distorcao(render('solo'), 18, 5500, 160), TEMPO * 3 / 4, 0.18, 3, 3000), -19, 0.25)
b = render('baixo'); entra(0.6 * S.lp(b, 180) + 0.5 * S.distorcao(b, 8, 2500, 60), -17); del b
entra(S.hp(S.formante_aah(render('coro')), 120), -18, 1.0)
entra(S.hp(render('arco'), 180), -24, 0.6)
entra(S.delay_pingpong(S.hp(render('pulso'), 200), TEMPO * 3 / 4, 0.35), -24, 0.5)
entra(S.lp(render('drone'), 600), -24, 0.4)
entra(render('martelo'), -16, 0.5)
entra(render('bumbo'), -16)
entra(render('caixa'), -18, 0.15)
entra(render('chimbal'), -27)
entra(render('pratos'), -25, 0.2)
entra(render('metal'), -26, 0.4)
entra(render('fx'), -24)
print('catedral…', flush=True)
entra(S.reverb(envio, seg=4.5, escuro=5000) * (0.2 + 0.8 * SILENCIO[:, None]), -21); del envio
mix = S.master(mix.astype(np.float64))
mix = S.fita_parando(mix[:int((T_FINAL + CAUDA) * S.SR)], CAUDA - 2 * TEMPO)   # o mundo desacelera e para
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / S.SR:.1f} s')
for (sec, cs, fl), a, b in zip(FORMA, INI, FIM):
    print(f'  {sec:22s} {10 * np.log10(np.mean(mix[int(a * S.SR):int(b * S.SR)] ** 2) + 1e-12):6.1f} dB')
