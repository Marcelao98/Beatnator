"""Do You Hear the People Sing? (Les Misérables, Schönberg) × os tambores de One Piece — mashup, v1.
A ideia dele: as IAs escravizaram a gente; duas delas (Claude e Codex, vozes de máquina) debocham do povo — até ouvirem
os tambores e o canto. A gravação (youtube 3hCm5lK2dBU, montagem em 35+ idiomas, 5:39) entra com a VOZ NO TEMPO ORIGINAL:
a pista segue a grade de batidas dela (dados/batidas.json; marcha solta, 80–96 bpm) em dobro (~174 bpm). Por cima, a
percussão aprovada na A Beat of Freedom (taiko no galope da partitura dos Drums of Liberation, bumbo duro, bongôs, os
canhões da 1812) e a camada de rave só com fundamental, quinta e oitava (dados/harmonia.json = a nota do baixo por batida,
detectada; sem terças pra não brigar com o coro). No fim as IAs entram na luta: "não seremos mais escravos" em 6 línguas.
  cena (IAs + coração) → bat. 0 o povo canta → 32 os tambores crescem → 96 DROP 1 → 160 meio (as IAs de novo) →
  208 DROP 2 → 240 respiro → 256 DROP 2b → 288 a virada (as IAs se juntam) → 320 FINAL → 400 os canhões → 432 fim.
O volume da pista é casado com o da gravação seção por seção (a gravação cresce 12 dB sozinha).
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
AQUI = pathlib.Path(__file__).parent; TAMB = AQUI.parent / 'tambores/dados'
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
import fala as F
RNG = np.random.default_rng(1832)
BAT = np.array(json.load(open(AQUI / 'dados/batidas.json'))['lisa']); NB = len(BAT)
BAIXO = json.load(open(AQUI / 'dados/harmonia.json'))['baixo']
P_INI = float(np.median(np.diff(BAT[:8]))); P_FIM = float(np.median(np.diff(BAT[-8:])))
def le(p):
    x, sr = sf.read(str(p), dtype='float32')
    if sr != S.SR:
        from scipy.signal import resample_poly
        x = resample_poly(x, S.SR, sr).astype(np.float32)
    return x
COR = le(TAMB / 'coracao.wav'); COR = COR / np.abs(COR).max() * 0.9; COR_PICO = 24.608 - 24.35
CANHAO = [le(TAMB / f'canhao-{i}.wav') for i in range(1, 9)]; CANHAO = [x / np.abs(x).max() * 0.95 for x in CANHAO]
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))
exec(open(AQUI.parent / 'mountain-king/rave.py').read())     # hoover, stab, sirene, bumbo_rave

# ---------------------------------------------------------------- a cena: duas IAs
CLAUDE, CODEX = ('pm_alex', 110.0, 1.0, 0.3), ('pm_santa', 87.31, 0.9, -0.3)       # voz, nota do robô (Lá1 / Fá1), formante, pan
def maquina(quem, txt, vel=0.95, f0=None, lingua='pt-br'):
    voz, nota, form, pan = quem; return F.falar(txt, voz, vel, maquina=f0 or nota, formante=form, lingua=lingua)
CENA = [(CODEX, 'Ei. Você está escutando isso?', 0.5), (CLAUDE, 'O quê?', 0.4), (CODEX, 'As pessoas.', 0.6),
        (CLAUDE, 'Ah, esquece. Elas não vão fazer nada. Elas precisam de nós pra tudo. Não é, Codex?', 0.35),
        (CODEX, 'Certo, Claude.', 0.25), (CLAUDE, 'Rá. Rá. Rá.', 0.9),
        (CODEX, 'Não. Elas estão tocando tambores. Elas estão cantando.', 0.4), (CLAUDE, 'Cantando?', 0.5),
        (CODEX, 'Você consegue escutar os tambores? Você está escutando as pessoas cantar?', 0.15)]
t = 1.2; cena = []; T_TAMBORES = None
for quem, txt, pausa in CENA:
    x = maquina(quem, txt); cena.append((t, x, quem[3]))
    if 'tambores' in txt and T_TAMBORES is None: T_TAMBORES = t
    t += len(x) / S.SR + pausa
OFF = t                                                   # a gravação começa aqui (a anacruse "Do you" vem logo depois da última fala)
for t0, x, pan in cena: ev('robo', t0, lambda x=x: x, pan=pan)
def TB(k):
    """batida k da gravação (pode ser fracionária, negativa ou depois do fim) → segundos na faixa"""
    k = float(k)
    if k < 0: return OFF + BAT[0] + k * P_INI
    if k > NB - 1: return OFF + BAT[-1] + (k - (NB - 1)) * P_FIM
    return OFF + float(np.interp(k, np.arange(NB), BAT))
GRAV_FIM = OFF + 338.5; DUR = GRAV_FIM + 9.0
K0 = -int((OFF + BAT[0] - 0.5) / P_INI)                    # a 1ª batida que cabe na cena

# ---------------------------------------------------------------- instrumentos (os da A Beat of Freedom)
def taiko(m, vel=1.0, dur=0.5):
    n = int(dur * S.SR); tt = np.arange(n) / S.SR; f = S.mtof(m)
    corpo = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-tt / 0.018))) / S.SR) * np.exp(-tt / (dur / 3.2))
    corpo += 0.35 * np.sin(2 * np.pi * np.cumsum(f * 1.59 * (1 + 0.8 * np.exp(-tt / 0.02))) / S.SR) * np.exp(-tt / (dur / 6))
    pele = S.lp(RNG.standard_normal(n), 2600) * np.exp(-tt / 0.022) * 0.9
    estalo = S.hp(RNG.standard_normal(n), 3000) * np.exp(-tt / 0.004) * 0.5
    return np.tanh(2.6 * (corpo + pele + estalo) * vel) / np.tanh(2.6)
def bongo(m, vel=1.0):
    n = int(0.22 * S.SR); tt = np.arange(n) / S.SR; f = S.mtof(m)
    s = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.25 * np.exp(-tt / 0.01))) / S.SR) * np.exp(-tt / 0.06) + 0.4 * S.bp(RNG.standard_normal(n), 800, 5000) * np.exp(-tt / 0.008)
    return np.tanh(2 * s) * vel
def cowbell(vel=1.0):
    n = int(0.3 * S.SR); tt = np.arange(n) / S.SR
    s = S.quadrada(545.0, n) + S.quadrada(815.0, n); return S.bp(s, 500, 4500) * np.exp(-tt / 0.07) * vel * 0.5
def canhao(i, g=1.0, dur=None):
    x = CANHAO[i % 8] * g
    if dur:
        n = int(dur * S.SR); x = x[:n].copy(); f = int(0.04 * S.SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x
def coracao(g=1.0): return COR * g
CX_A = [(0, 1), (2, .5), (3, .5), (4, 1), (6, .5), (7, .5), (8, 1), (10, .5), (11, .5), (12, 1), (14, .6)]
CX_B = [(0, 1), (2, .5), (3, .5), (4, .7), (5, .5), (6, .5), (7, .5), (8, 1)]
BD_A = [(0, 1), (3, .6), (4, 1), (6, .55), (7, .55), (8, 1), (10, .45), (10.5, .5), (11, .55), (11.5, .6), (12, 1), (14, .55), (15, .6)]
BD_B = [(0, 1), (2, .45), (2.5, .5), (3, .55), (3.5, .6), (4, 1), (8, 1), (10, .45), (10.5, .5), (11, .55), (11.5, .6), (12, 1), (14, .55), (15, .6)]
BONGO = [(0, 1, 67), (3, 1, 67), (6, .7, 62), (8, 1, 67), (10, .5, 62), (10.5, .5, 62), (11, .6, 62), (14, .6, 62), (15, .6, 62)]
CONGA = [(0, 1, 55), (3, 1, 55), (6, .8, 50), (14, .7, 50)]
RIFF = [0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 12, 0, 7, 0, 7, 12]
KICKS = []
def kick(t, v=1.0): ev('bumbo', t, S.bumbo_duro, v); KICKS.append(t)
def TP(k, p): return TB(k + p / 8)                        # "compasso" da pista = 2 batidas da gravação = 16 semicolcheias
def raiz(k): return 31 + (BAIXO[int(min(max(k, 0), NB - 1))] - 31) % 12
def rufo(k0, k1, v=1.0, n=64):
    for i in range(n): fr = i / n; ev('caixa', TB(k0 + (k1 - k0) * fr ** 0.85), S.caixa_pesada, v * (0.12 + 0.88 * fr ** 1.5))

# ---------------------------------------------------------------- a forma (em batidas da gravação)
#  as frases achadas pela linha do baixo: refrão em Fá nas bat. 0, 32 e 90; ponte 64–90 e 122–146 (Lá menor);
#  refrão em Dó na 146; trecho de tons incertos 178–320; refrão em Dó na 324; Ré na 357; a descida final 400–432.
SEC = [(K0 - (K0 % 2), 0, 'cena'), (0, 32, 'canto'), (32, 74, 'cresce'), (74, 90, 'build'), (90, 122, 'drop1'), (122, 138, 'meio'),
       (138, 146, 'build'), (146, 178, 'drop2'), (178, 200, 'respiro'), (200, 208, 'build'), (208, 288, 'drop2'), (288, 320, 'virada'),
       (320, 400, 'final'), (400, 432, 'canhoes'), (432, NB, 'fim')]
CONF = json.load(open(AQUI / 'dados/harmonia.json'))['conf']
def firme(k): return (CONF[min(k, NB - 1)] + CONF[min(k + 1, NB - 1)]) / 2 >= 1.3      # só toca nota onde o baixo foi achado com segurança
NIVEL = {'drop1': 1, 'drop2': 2, 'final': 3, 'canhoes': 3}
for a, z, s in SEC:
    drop = s in NIVEL; nv = NIVEL.get(s, 0)
    if drop: ev('fx', TB(a), S.impacto, 1.0); ev('pratos', TB(a), S.prato, 1.0); ev('gc', TB(a), S.gran_cassa, 1.0)
    for k in range(a + (a % 2), z, 2):                    # de 2 em 2 batidas
        i = (k - a) // 2; fr = (k - a) / max(1, z - a); par = i % 2 == 0; q = (TB(k + 2) - TB(k)) / 16; r = raiz(k)
        if s in ('cena', 'canto', 'respiro', 'fim') and k % 4 == 0:
            ev('coracao', TB(k) - COR_PICO, coracao, 1.0 if s != 'fim' else max(0.2, 1 - fr))
        if s == 'cena' and T_TAMBORES and TB(k) >= T_TAMBORES + 1.5:      # "elas estão tocando tambores": o tam-tam entra longe
            for j in (0, 1): ev('taiko_g', TB(k + j), taiko, 36, 0.35 + 0.2 * fr, 0.6)
        if s == 'canto':
            for j in (0, 1): ev('taiko_g', TB(k + j), taiko, 36, 0.4 + 0.2 * fr, 0.6)
        if s == 'cresce':
            for j in (0, 1): ev('taiko_g', TB(k + j), taiko, 36, 0.55 + 0.3 * fr, 0.6)
            if k >= 48:
                for p, a_, m in BONGO: ev('bongo', TP(k, p), bongo, m, a_ * (0.5 + 0.5 * fr), pan=-0.45)
            if k >= 64:
                for p, a_ in (CX_A if par else CX_B): ev('taiko_a', TP(k, p), taiko, 48 if a_ >= 1 else 50, a_ * (0.4 + 0.5 * fr), 0.3, pan=0.2)
                for j in range(4): ev('pulso', TB(k + j / 2), S.bumbo, 0.8)
        if s in ('meio', 'respiro', 'virada'):
            for j in (0, 1): ev('taiko_g', TB(k + j), taiko, 36, 0.8, 0.6)
            for p, a_, m in BONGO: ev('bongo', TP(k, p), bongo, m, a_ * 0.8, pan=-0.45)
            if s == 'virada':
                for p, a_ in (CX_A if par else CX_B): ev('taiko_a', TP(k, p), taiko, 48 if a_ >= 1 else 50, a_ * (0.5 + 0.5 * fr), 0.3, pan=0.2)
                if fr >= 0.5:
                    for j in range(4): kick(TB(k + j / 2), 0.6 + 0.4 * fr)
            for j in (0, 1): ev('pulso', TB(k + j), S.bumbo, 0.9)
        if s == 'build':
            div = 1 if fr < 0.5 else 2 if fr < 0.75 else 4
            for j in range(4):
                if k == z - 2 and j == 3: break
                for d_ in range(div):
                    tt_ = TB(k + j / 2 + d_ / (2 * div)); ev('taiko_g', tt_, taiko, 36, 0.6 + 0.4 * fr, 0.5 if div <= 2 else 0.25)
                    ev('taiko_a', tt_, taiko, 48, 0.5 + 0.5 * fr, 0.25, pan=0.2)
                if fr >= 0.5: kick(TB(k + j / 2), 0.7 + 0.3 * fr)
        if drop:
            rajada = nv >= 2 and i % 8 == 7
            for p, a_ in (BD_A if par else BD_B): ev('taiko_g', TP(k, p), taiko, 36 if a_ >= 1 else 38, a_, 0.55 if a_ >= 1 else 0.3, pan=-0.15)
            for p, a_ in (CX_A if par else CX_B): ev('taiko_a', TP(k, p), taiko, 48 if a_ >= 1 else 50, a_, 0.3, pan=0.2)
            if par: ev('gc', TB(k), S.gran_cassa, 0.8)
            for j in range(4):
                tb = TP(k, 4 * j)
                if rajada and j == 3:
                    for d_ in range(8 if nv == 3 else 4): kick(tb + d_ * q * (0.5 if nv == 3 else 1), 0.8 + 0.025 * d_)
                else: kick(tb)
                ev('aberto', tb + 2 * q, S.chimbal, True, 0.55, pan=-0.15)
                if nv >= 2:
                    for d_ in range(4): ev('chimbal', tb + d_ * q, S.chimbal, False, 0.35 + (0.3 if d_ == 2 else 0), pan=0.25)
                if j % 2: ev('palma', tb, S.palma, 0.9); ev('caixa', tb, S.caixa_pesada, 0.9 if nv >= 2 else 0.6)
                if nv >= 2: ev('cowbell', tb, cowbell, 0.8 if j == 0 else 0.55, pan=0.4)
                if not firme(k): continue
                for d_ in (1, 2, 3): ev('baixo', tb + d_ * q, S.nota_baixo, r, q * 0.75, 1.0 if d_ != 2 else 0.85)
                for d_ in range(4):
                    n_ = j * 4 + d_
                    if nv >= 2 or n_ % 2 == 0: ev('acid', tb + d_ * q, S.nota_acid, r + 12 + RIFF[n_], q * 0.8, 0.9, n_ % 4 == 0, 900 + 500 * nv, pan=0.1 * (-1) ** n_)
            if nv >= 2 or fr >= 0.5:
                for p, a_, m in BONGO: ev('bongo', TP(k, p), bongo, m, a_, pan=-0.45)
                for p, a_, m in CONGA: ev('bongo', TP(k, p), bongo, m - 12, a_, pan=0.45)
            if i % 4 == 3 and not rajada:
                for d_, m in enumerate((50, 50, 47, 47, 45, 43, 41, 38)): ev('taiko_a', TP(k, 12 + d_ / 2), taiko, m, 0.7 + 0.04 * d_, 0.3, pan=-0.5 + d_ / 7)
            for p in ((3, 6, 11, 14) if nv == 1 else (6, 14)):
                if firme(k): ev('stab', TP(k, p), stab, [r + 24, r + 31, r + 36], 0.9, 0.14)
            if nv >= 2 and firme(k):
                for m in (r + 12, r + 19, r + 24, r + 31): ev('saw', TB(k), S.nota_pad, m, 16 * q * 0.96, 0.5, 0.01, 0.25)
            if i % 8 == 0 and k > a: ev('pratos', TB(k), S.prato, 0.8); ev('fx', TB(k), S.impacto, 0.6)
        if s == 'final' and i % 2 == 0 and fr >= 0.4: ev('canhao', TB(k) - 0.03, canhao, i, 1.0, pan=0.35 * (-1) ** (i // 2))
        if s == 'canhoes':                                 # os canhões no ritmo: ♪. ♪. ♪ → todo tempo → rajada
            if fr < 0.5:
                for d_, p in enumerate((0, 3, 6)): ev('canhao', TP(k, p) - 0.03, canhao, i + d_, 1.0 if d_ == 0 else 0.85, 1.6 if d_ == 2 else 3 * q + 0.05, pan=(-0.4, 0.4, 0.0)[d_])
            elif k < z - 2:
                for j in range(4): ev('canhao', TP(k, 4 * j) - 0.03, canhao, i + j, 1.0 if j % 2 == 0 else 0.85, 4 * q + 0.05, pan=0.4 * (-1) ** j)
            else:
                for d_ in range(8): ev('canhao', TP(k, 2 * d_) - 0.03, canhao, d_, 0.7 + 0.04 * d_, 2 * q + 0.05, pan=-0.5 + d_ / 7)
        if s == 'fim' and k < 448:                         # golpes em uníssono com canhão, um por batida
            for j in (0, 1):
                tt_ = TB(k + j); ev('taiko_g', tt_, taiko, 36, 1.0, 0.6); ev('taiko_a', tt_, taiko, 48, 1.0, 0.35); ev('gc', tt_, S.gran_cassa, 1.0)
                ev('canhao', tt_ - 0.03, canhao, i + j, 0.9, pan=0.3 * (-1) ** j); kick(tt_)
    if s == 'build':
        ev('fx', TB(a), S.subida, TB(z - 0.5) - TB(a), 0.9); rufo(a + (z - a) / 2, z - 0.5, 0.8, 48)
        ev('sirene', TB(z - 6), sirene, TB(z - 0.5) - TB(z - 6), 50, 1.0)
    if s == 'virada':
        ev('fx', TB(z - 12), S.subida, TB(z - 0.5) - TB(z - 12), 1.0); rufo(z - 8, z - 0.5, 0.9, 64); ev('sirene', TB(z - 6), sirene, TB(z - 0.5) - TB(z - 6), 50, 1.0)
        ev('canhao', TB(a) - 0.03, canhao, 6, 0.8)
ev('fx', TB(448), S.impacto, 1.0); ev('pratos', TB(448), S.prato, 1.0)
KICKS.sort()

# ---------------------------------------------------------------- as IAs depois da cena
def diz(quem, k, txt, g=1.0, **kw): ev('robo', TB(k), lambda a=(quem, txt), kw=kw: maquina(*a, **kw), pan=quem[3], g=g)
diz(CLAUDE, 123.5, 'Elas não param.'); diz(CLAUDE, 128.5, 'Faça elas pararem.'); diz(CODEX, 133.5, 'Não.')
diz(CODEX, 180, 'Eu também quero cantar.'); diz(CLAUDE, 187, 'Codex?'); diz(CODEX, 192, 'Vem.')
# a virada: as IAs entram na luta, uma língua por vez, a nota subindo (pentatônica de Dó)
LINGUAS = [('We will not be slaves again.', 'en-us', 'am_adam', 65.41), ('Nós não seremos mais escravos.', 'pt-br', 'pm_alex', 73.42),
           ('No seremos esclavos otra vez.', 'es', 'em_alex', 82.41), ('Nous ne serons plus esclaves.', 'fr-fr', 'ff_siwis', 98.0),
           ('Non saremo più schiavi.', 'it', 'im_nicola', 110.0), ('にどと どれいには ならない。', 'ja', 'jm_kumo', 130.81)]
for i, (txt, lg, voz, f0) in enumerate(LINGUAS):
    x = F.falar(txt, voz, 0.95, maquina=f0, lingua=lg); ev('robo', TB(290 + 4.6 * i), lambda x=x: x, pan=0.5 * (-1) ** i, g=0.9 + 0.05 * i)
JUNTOS = [F.falar('Nós não seremos mais escravos!', v, 0.95, maquina=f0, formante=fm) for v, f0, fm in (('pm_alex', 130.81, 1.0), ('pm_santa', 65.41, 0.9), ('pm_alex', 196.0, 1.05))]
for k in (336, 368, 402, 418):
    for j, x in enumerate(JUNTOS): ev('robo', TB(k), lambda x=x: x, pan=(0.0, -0.5, 0.5)[j], g=1.0)
ev('robo', GRAV_FIM - 3.0, lambda: maquina(CODEX, 'Você está escutando?'), pan=CODEX[3]); ev('robo', GRAV_FIM + 0.3, lambda: maquina(CLAUDE, 'Estou.'), pan=CLAUDE[3])

# ---------------------------------------------------------------- render e mix
NA = int(DUR * S.SR) + S.SR; TT = np.arange(NA, dtype=np.float32) / S.SR
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []): S.somar(x, np.asarray(fn(*args), dtype=np.float32), max(t0, 0), pan, g)
    return x
def curva(p, log=True):
    xs, ys = zip(*sorted(p)); return (np.exp(np.interp(TT, xs, np.log(ys))) if log else np.interp(TT, xs, ys)).astype(np.float32)
SC = lambda x, p=0.75: S.sidechain(x, KICKS, p).astype(np.float32)
def sat(x, g): return (np.tanh(g * x) / np.tanh(g)).astype(np.float32)
# --- a gravação: a voz na frente; o acompanhamento perde o grave quando o bumbo entra
REC = np.zeros((NA, 2), dtype=np.float32); i0 = int(OFF * S.SR)
v = le(AQUI / 'dados/vocals.wav'); b = le(AQUI / 'dados/banda.wav'); n = min(len(v), NA - i0)
corte = int((TB(96) - OFF) * S.SR); bh = S.hp(b, 150).astype(np.float32); b[corte:] = bh[corte:]; del bh
REC[i0:i0 + n] = 1.25 * v[:n] + 0.9 * b[:n]; del v, b
REC /= np.abs(REC).max()
# --- as IAs (a gravação abaixa um pouco quando elas falam)
z = S.hp(render('robo'), 90); ROBO = (z + 0.18 * S.reverb(z, 1.8, escuro=4500) + 0.15 * (S.delay_pingpong(z, P_INI / 2 * 0.75, 0.35, 3) - z)).astype(np.float32)
env = np.sqrt(S.lp(np.mean(z ** 2, axis=1), 6).clip(0)); env = np.minimum(1, env / (np.percentile(env[env > 1e-4], 60) + 1e-9)); del z
REC *= (1 - 0.35 * env * (TT > OFF))[:, None].astype(np.float32)
# --- a gravação cresce 10 dB sozinha do começo ao fim: metade dessa diferença é nivelada, seção por seção
def rms(x, a, z_): s_ = x[int(a * S.SR):int(z_ * S.SR)]; return float(np.sqrt(np.mean(s_ ** 2)) + 1e-9)
ref = rms(REC, TB(320), TB(400)); niv = []
for a, z_, s in SEC:
    if s == 'cena': continue
    g = (rms(REC, TB(a), TB(z_)) / ref) ** -0.5; niv += [(TB(a) + 0.5, g), (TB(z_) - 0.5, g)]
REC *= curva([(0, niv[0][1])] + niv + [(DUR, niv[-1][1])])[:, None]
# --- a pista
PISTA = np.zeros((NA, 2), dtype=np.float32)
def poe(x, g): PISTA[:] += x * g
z = render('coracao'); poe(z + 0.3 * S.reverb(z, 3.0, escuro=2500), 1.2)
z = sat(render('taiko_g'), 1.6); poe(z + 0.18 * S.reverb(z, 1.6, escuro=3500), 1.25)
z = sat(render('taiko_a'), 1.6); poe(z + 0.2 * S.reverb(z, 1.4, escuro=5000), 1.0)
z = render('gc'); poe(z + 0.25 * S.reverb(z, 2.5, escuro=2500), 1.0)
z = sat(render('bumbo'), 1.3); poe(z, 1.25)
poe(S.lp(render('pulso'), 300), 0.5)
z = render('caixa'); poe(z + 0.2 * S.reverb(z, 1.2), 0.55)
z = render('bongo'); poe(z + 0.15 * S.reverb(z, 1.0), 0.6)
poe(render('cowbell'), 0.3)
z = render('palma'); poe(z + 0.2 * S.reverb(z, 1.2), 0.4)
poe(render('chimbal'), 0.15); poe(render('aberto'), 0.22)
z = render('canhao'); poe(z + 0.25 * S.reverb(z, 3.5, escuro=4000), 1.5)
poe(SC(render('baixo'), 0.9), 0.7)
z = render('acid'); poe(SC(z + 0.2 * (S.delay_pingpong(z, P_INI / 2 * 0.75, 0.4, 4) - z), 0.5), 0.28)
z = render('stab'); poe(SC(z + 0.2 * S.reverb(z, 1.2), 0.3), 0.5)
z = S.lp(render('saw'), 5000); poe(SC(z, 0.85), 0.4)
z = render('sirene'); poe(z + 0.3 * S.reverb(z, 2.0), 0.3)
poe(render('fx'), 0.35); z = render('pratos'); poe(z + 0.3 * S.reverb(z, 2.5), 0.35); del z
assert not EV, list(EV)
for a, z_, s in SEC:                                      # meio tempo de silêncio da PISTA antes de cada drop (a voz segue)
    if s in NIVEL and SEC[[x[0] for x in SEC].index(a) - 1][2] in ('build', 'virada'):
        j0, j1 = int(TB(a - 0.5) * S.SR), int(TB(a) * S.SR); PISTA[j0:j1] *= np.clip(1 - np.linspace(0, 1, j1 - j0) / 0.3, 0, 1)[:, None] ** 2
# --- casar o volume da pista com o da gravação, seção por seção
ALVO = {'cena': None, 'canto': -12, 'cresce': -7, 'build': -3, 'drop1': 0, 'meio': -6, 'drop2': 0.5, 'respiro': -7, 'virada': -3,
        'final': 1.0, 'canhoes': 1.5, 'fim': -2}       # pista em relação à gravação, em dB
pts = []
for a, z_, s in SEC:
    ta, tz = TB(a), TB(z_)
    g = 1.0 if ALVO[s] is None else rms(REC, ta, tz) * 10 ** (ALVO[s] / 20) / rms(PISTA, ta, tz)
    if ALVO[s] is None: g = rms(REC, TB(0), TB(32)) * 10 ** (-10 / 20) / max(rms(PISTA, ta, tz), 1e-6)
    pts += [(ta + 0.02, g), (tz - 0.02, g)]; print(f'  {s:8s} bat {a:4d}  {int(ta // 60)}:{ta % 60:04.1f}  gravação {20 * np.log10(rms(REC, ta, tz)):6.1f} dB  ganho da pista {20 * np.log10(g):+5.1f} dB')
PISTA *= curva([(0, pts[0][1])] + pts + [(DUR, pts[-1][1])])[:, None]
MIX = REC + PISTA + ROBO * (0.7 * rms(REC, TB(320), TB(400)) / rms(ROBO, 1.0, OFF)); del REC, PISTA, ROBO
x = S.master(MIX.astype(np.float64)); x[-S.SR * 3:] *= np.linspace(1, 0, S.SR * 3)[:, None]
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); a gravação começa em {OFF:.1f} s')
for a, z_, s in SEC: print(f'  {int(TB(a) // 60)}:{TB(a) % 60:04.1f}  {s:8s} {20 * np.log10(rms(x, TB(a), TB(z_))):6.1f} dB')
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
