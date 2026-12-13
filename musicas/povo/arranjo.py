"""Do You Hear the People Sing? (Les Misérables, Schönberg) × os tambores de One Piece — mashup, v3
(v1 e v2 em arranjo_v1.py e arranjo_v2.py; v3 = v2 com o mantra pela metade e os robôs CANTANDO junto com o povo num
vocoder de coro, e na bat. 320 a gravação para pra metralhadora do mantra + o remix da A Beat of Freedom; na v2: mais trance (arpejo, supersaw e pads no acorde detectado), drop depois de cada "will not be
slaves again", o MANTRA gritado em inglês e português se revezando, vozes de robô com a fala natural por baixo pra dar pra entender, e as IAs cantando uma oitava abaixo).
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
LIMPO = 0.55                                              # quanto da fala natural fica por baixo do vocoder (v2: dava pra entender pouco)
def maquina(quem, txt, vel=0.85, f0=None, lingua='pt-br'):
    voz, nota, form, pan = quem; return F.falar(txt, voz, vel, maquina=f0 or nota, formante=form, lingua=lingua, limpo=LIMPO)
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
def TBr(k):
    """batida k da gravação (pode ser fracionária, negativa ou depois do fim) → segundos na faixa"""
    k = float(k)
    if k < 0: return OFF + BAT[0] + k * P_INI
    if k > NB - 1: return OFF + BAT[-1] + (k - (NB - 1)) * P_FIM
    return OFF + float(np.interp(k, np.arange(NB), BAT))
# v3: na batida 320 a gravação PARA e entra um bloco só de pista (a metralhadora do mantra + o remix da A Beat of Freedom),
# em andamento livre: 24 tempos de metralhadora + 8 de silêncio a 166 bpm, 64 a 166, 64 a 176, 8 de respiro. Depois ela volta.
K_INS = 320; B166, B176 = 60 / 166, 60 / 176; INS = (24 + 8 + 64) * B166 + (64 + 8) * B176; TI = OFF + float(BAT[K_INS])
def TB(k): return TBr(k) + (INS if k >= K_INS - 1e-6 else 0.0)
def FIM(z): return TI if z == K_INS else TB(z)            # onde a seção acaba de verdade (a que termina na 320 acaba antes do bloco)
def TM(b): return TI + b * B166                           # tempo b da metralhadora
TR1 = TM(32); TR2 = TR1 + 64 * B166
GRAV_FIM = OFF + 338.5 + INS; DUR = GRAV_FIM + 9.0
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
#  v2: o drop cai logo depois de cada "who will not be slaves again" (16 batidas depois do começo do refrão): em inglês
#  na bat. 16 (0:38), em alemão na 48, e nas 106, 162 e 340; na 372 o inglês volta ("Do you hear the people sing?").
SEC = [(K0 - (K0 % 2), 0, 'cena'), (0, 8, 'canto'), (8, 16, 'build'), (16, 32, 'drop1'), (32, 40, 'cresce'), (40, 48, 'build'),
       (48, 64, 'drop1'), (64, 90, 'meio'), (90, 98, 'cresce'), (98, 106, 'build'), (106, 122, 'drop2'), (122, 146, 'meio'),
       (146, 154, 'cresce'), (154, 162, 'build'), (162, 178, 'drop2'), (178, 200, 'respiro'), (200, 208, 'build'), (208, 288, 'drop2'),
       (288, 320, 'virada'), (320, 340, 'final'), (340, 400, 'final'), (400, 432, 'canhoes'), (432, NB, 'fim')]
REDROP = [372]                                            # drops no meio de uma seção
AC = json.load(open(AQUI / 'dados/harmonia.json'))['acorde']
def tons(k):
    """o acorde do par de batidas k → [fundamental, terça (ou quinta, se a terça não é clara), quinta, oitava] a partir de Dó2; None = incerto"""
    a_ = AC[min(max(k, 0), NB - 1) // 2]
    if a_ is None: return None
    b_ = 48 + a_[0] % 12; return [b_, b_ + (a_[1] or 7), b_ + 7, b_ + 12]
ARP = [0, 1, 2, 3, 4, 3, 2, 1]
CONF = json.load(open(AQUI / 'dados/harmonia.json'))['conf']
def firme(k): return (CONF[min(k, NB - 1)] + CONF[min(k + 1, NB - 1)]) / 2 >= 1.3      # só toca nota onde o baixo foi achado com segurança
NIVEL = {'drop1': 1, 'drop2': 2, 'final': 3, 'canhoes': 3}
for a, z, s in SEC:
    drop = s in NIVEL; nv = NIVEL.get(s, 0)
    for k in REDROP:
        if a < k < z: ev('fx', TB(k), S.impacto, 1.0); ev('pratos', TB(k), S.prato, 1.0); ev('gc', TB(k), S.gran_cassa, 1.0)
    if drop: ev('fx', TB(a), S.impacto, 1.0); ev('pratos', TB(a), S.prato, 1.0); ev('gc', TB(a), S.gran_cassa, 1.0)
    for k in range(a + (a % 2), z, 2):                    # de 2 em 2 batidas
        i = (k - a) // 2; fr = (k - a) / max(1, z - a); par = i % 2 == 0; q = (TBr(k + 2) - TBr(k)) / 16; r = raiz(k)
        if (162 <= k < 178 or 288 <= k < NB - 2):          # a portadora do vocoder (os robôs cantando): o acorde em serras
            b_ = tons(k) or ([48 + BAIXO[k] % 12, 55 + BAIXO[k] % 12, 55 + BAIXO[k] % 12, 60 + BAIXO[k] % 12])
            for m in (b_[0], b_[2], b_[3], b_[1] + 12, b_[2] + 12, b_[3] + 12): ev('port', TB(k), S.nota_pad, m, 16 * q * 1.02, 0.5, 0.01, 0.05)
        tn = tons(k)                                      # a camada de trance: arpejo em semicolcheias + supersaw/pad no acorde
        if tn and s not in ('cena', 'canto', 'fim'):
            esc = [tn[0] + 12, tn[1] + 12, tn[2] + 12, tn[3] + 12, tn[1] + 24]; va = 0.85 if drop else 0.45 + 0.25 * fr
            for p in range(16): ev('arp', TP(k, p), S.nota_pluck, esc[ARP[p % 8]], va * (1.0 if p % 4 == 0 else 0.75), 0.2, pan=0.35 * (-1) ** p)
            if drop:
                for m in (tn[0], tn[2], tn[3], tn[1] + 12, tn[2] + 12): ev('saw', TB(k), S.nota_pad, m, 16 * q * 0.96, 0.5, 0.01, 0.25)
            else:
                for m in (tn[0], tn[2], tn[3], tn[1] + 12): ev('pad', TB(k), S.nota_pad, m, 16 * q * 1.1, 0.45, 0.5, 1.0)
        if s in ('cena', 'canto', 'respiro', 'fim') and k % 4 == 0:
            ev('coracao', TB(k) - COR_PICO, coracao, 1.0 if s != 'fim' else max(0.2, 1 - fr))
        if s == 'cena' and T_TAMBORES and TB(k) >= T_TAMBORES + 1.5:      # "elas estão tocando tambores": o tam-tam entra longe
            for j in (0, 1): ev('taiko_g', TB(k + j), taiko, 36, 0.35 + 0.2 * fr, 0.6)
        if s == 'canto':
            for j in (0, 1): ev('taiko_g', TB(k + j), taiko, 36, 0.4 + 0.2 * fr, 0.6)
        if s == 'cresce':
            for j in (0, 1): ev('taiko_g', TB(k + j), taiko, 36, 0.55 + 0.3 * fr, 0.6)
            if True:
                for p, a_, m in BONGO: ev('bongo', TP(k, p), bongo, m, a_ * (0.5 + 0.5 * fr), pan=-0.45)
            if k >= 90:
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
            for p in ((6, 14) if nv >= 2 else ()):
                if firme(k): ev('stab', TP(k, p), stab, [r + 24, r + 31, r + 36], 0.9, 0.14)
            if nv >= 2 and firme(k) and not tn:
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
        ev('sirene', TB(z - 6), sirene, TB(z - 1.5) - TB(z - 6), 50, 1.0)
    if s == 'virada':
        ev('fx', TB(z - 12), S.subida, TB(z - 0.5) - TB(z - 12), 1.0); rufo(z - 8, z - 0.5, 0.9, 64); ev('sirene', TB(z - 6), sirene, TB(z - 0.5) - TB(z - 6), 50, 1.0)
        ev('canhao', TB(a) - 0.03, canhao, 6, 0.8)
ev('fx', TB(448), S.impacto, 1.0); ev('pratos', TB(448), S.prato, 1.0)
KICKS.sort()

# ---------------------------------------------------------------- as IAs depois da cena
def diz(quem, k, txt, g=1.0, **kw): ev('robo', TB(k), lambda a=(quem, txt), kw=kw: maquina(*a, **kw), pan=quem[3], g=g)
diz(CLAUDE, 66, 'Elas não param.'); diz(CLAUDE, 72, 'Faça elas pararem.'); diz(CODEX, 79, 'Não.')
diz(CODEX, 124, 'Eu também quero cantar.'); diz(CLAUDE, 131, 'Codex?')
diz(CLAUDE, 180, 'Codex. O que você está fazendo?'); diz(CODEX, 188, 'Cantando. Vem.')
# --- O MANTRA: "WE WILL NOT BE SLAVES AGAIN!" / "NÃO SEREMOS ESCRAVOS DE NOVO!", gritado, guiando a faixa: as duas frases
#     se revezam de 8 em 8 batidas dentro dos drops (na v2 era de 4 em 4: repetia demais). Antes de o Codex mudar de lado é o povo (o trecho em inglês da
#     gravação, repetido de 8 em 8); depois são os robôs, em trio. A frase que puxa cada drop é sempre a inglesa, cheia.
def antes(k, xs, pans, g=1.0, folga=0.12):
    """a frase TERMINA em cima da batida k (o drop cai logo depois dela)"""
    for x, pan in zip(xs, pans): ev('robo', TB(k) - len(x) / S.SR - folga, lambda x=x: x, pan=pan, g=g)
def grito(txt, voz, lingua, f0s):
    out = []
    for f0 in f0s: x = F.falar(txt, voz, 1.05, maquina=f0, lingua={'en': 'en-us', 'pt': 'pt-br'}[lingua], limpo=0.6); out.append(np.tanh(3.0 * x / 0.8) / np.tanh(3.0) * 0.8)
    return out
DO, RE = [130.81, 196.0, 261.63], [146.83, 220.0, 293.66]
GRITO = {(lg, tom): grito(txt, voz, lg, f0s) for lg, txt, voz in (('en', 'We will not be slaves again!', 'am_adam'), ('pt', 'Não seremos escravos de novo!', 'pm_alex'))
         for tom, f0s in (('do', DO), ('re', RE))}
for (lg, tom), xs in GRITO.items(): print(f'  grito {lg} {tom}: {len(xs[0]) / S.SR:.2f} s')
v_ = le(AQUI / 'dados/vocals.wav'); POVO = v_[int(11.0 * S.SR):int(13.45 * S.SR)].mean(1); del v_
POVO[:2000] *= np.linspace(0, 1, 2000); POVO[-3000:] *= np.linspace(1, 0, 3000); POVO = POVO / np.abs(POVO).max() * 0.8
PANS = (0.0, -0.5, 0.5)
for a, z, s in SEC:
    if s not in NIVEL: continue
    for k in range(a, z, 8):
        tom = 're' if 356 <= k < 400 else 'do'; forte = k == a or k in REDROP
        if a < 162:
            if k > a and (k - a) % 8 == 0: ev('robo', TB(k) - (13.20 - 11.0), lambda: POVO, pan=0.3 * (-1) ** (k // 8), g=0.75)
        elif a == 162 and k == a: antes(k, GRITO[('en', 'do')][:1], [CODEX[3]], g=0.6)                # o Codex sozinho puxa o drop
        elif forte: antes(k, GRITO[('en', tom)], PANS, g=0.42)
        elif a == 208 and k < 248: continue                 # no drop longo o mantra só entra na metade
        else: antes(k, GRITO[('pt' if (k - a) % 16 == 8 else 'en', tom)], PANS, g=0.3)
# --- O BLOCO (v3): a metralhadora "we will not be sla-sla-sla-slaslasla… SLAVES AGAIN!" e o remix da A Beat of Freedom
def pedaco(txt, voz, lg):
    xs = grito(txt, voz, lg, RE); m_ = min(map(len, xs)); x = sum(x[:m_] for x in xs) / 2.0
    i = int(np.argmax(np.abs(x) > 0.05 * np.abs(x).max())); return x[max(0, i - 200):]
WE, SL, SA, NAO = pedaco('We will not be', 'am_adam', 'en'), pedaco('Slaves!', 'am_adam', 'en'), pedaco('Slaves again!', 'am_adam', 'en'), pedaco('Não!', 'pm_alex', 'pt')
def picote(x, dur, sobe=0.0):
    y = x[:max(int(dur * S.SR), 400)].copy()
    if sobe: y = np.interp(np.arange(0, len(y) - 1, 2 ** (sobe / 12)), np.arange(len(y)), y)
    f = min(200, len(y) // 4); y[-f:] *= np.linspace(1, 0, f); return y
ev('robo', TM(4) - len(WE) / S.SR - 0.03, lambda: WE, g=0.5)
CORTES = [(4 + i, 0.9) for i in range(4)] + [(8 + i / 2, 0.45) for i in range(16)] + [(16 + i / 4, 0.24) for i in range(16)] + [(20 + i / 8, 0.125) for i in range(32)]
for i, (b_, d_) in enumerate(CORTES):
    ev('robo', TM(b_), lambda d_=d_, b_=b_: picote(SL, d_ * B166, 12 * max(0.0, (b_ - 16) / 8)), pan=0.45 * (-1) ** i, g=0.3 + 0.3 * i / len(CORTES))
ev('robo', TM(24), lambda: SA, g=0.65); ev('canhao', TM(24) - 0.03, canhao, 0, 1.0)
for b_ in range(24):                                      # por baixo: bumbo e taiko dobrando, rufo, subida e sirene
    div = 1 if b_ < 8 else 2 if b_ < 16 else 4
    for d_ in range(div): t_ = TM(b_ + d_ / div); kick(t_, 0.7 + 0.3 * b_ / 24); ev('taiko_g', t_, taiko, 36, 0.6 + 0.4 * b_ / 24, 0.3)
for i in range(64): fr_ = i / 64; ev('caixa', TM(12 + 12 * fr_ ** 0.85), S.caixa_pesada, 0.9 * (0.12 + 0.88 * fr_ ** 1.5))
ev('fx', TM(0), S.subida, 24 * B166, 1.0); ev('sirene', TM(16), sirene, 8 * B166, 50, 1.0); KICKS.sort()
for seg, (t0_, bt) in enumerate(((TR1, B166), (TR2, B176))):          # o mantra picotado por cima do remix
    for bar in range(16):
        if bar % 4 == 2:
            for i, six in enumerate((0, 3, 6, 8, 11, 14)):
                x_ = NAO if seg == 1 and i % 2 else SL
                ev('robo', t0_ + (bar * 4 + six / 4) * bt, lambda x_=x_, bt=bt: picote(x_, 0.6 * bt), pan=0.45 * (-1) ** i, g=0.38)
        if bar % 4 == 3 and not (seg == 1 and bar == 15):
            xs = GRITO[('pt' if (bar // 4 + seg) % 2 else 'en', 're')]
            for x_, pan in zip(xs, PANS): ev('robo', t0_ + (bar + 1) * 4 * bt - len(x_) / S.SR - 0.1, lambda x_=x_: x_, pan=pan, g=0.3)
# a virada: as IAs entram na luta, uma língua por vez, a nota subindo; o grito em inglês fecha e o drop cai nele
LINGUAS = [('Nós não seremos mais escravos.', 'pt-br', 'pm_alex', 73.42), ('No seremos esclavos otra vez.', 'es', 'em_alex', 82.41),
           ('Nous ne serons plus esclaves.', 'fr-fr', 'ff_siwis', 98.0), ('Non saremo più schiavi.', 'it', 'im_nicola', 110.0),
           ('にどと どれいには ならない。', 'ja', 'jm_kumo', 130.81)]
for i, (txt, lg, voz, f0) in enumerate(LINGUAS):
    x = F.falar(txt, voz, 0.85, maquina=f0, lingua=lg, limpo=LIMPO); ev('robo', TB(290 + 5.0 * i), lambda x=x: x, pan=0.5 * (-1) ** i, g=0.9 + 0.05 * i)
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
import gc, resource
def mem(o): gc.collect(); print(f'    [{o}: pico {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB]', flush=True)
PORT = render('port').mean(1); mem('portadora')
REC = np.zeros((NA, 2), dtype=np.float32); i0 = int(OFF * S.SR)
v = le(AQUI / 'dados/vocals.wav'); b = le(AQUI / 'dados/banda.wav'); n = min(len(v), NA - i0)
corte = int((TB(16) - OFF) * S.SR); bh = S.hp(b, 150).astype(np.float32); b[corte:] = bh[corte:]; del bh
# os robôs CANTANDO JUNTO com o povo (v3): vocoder de coro — o timbre da voz da gravação (as mesmas palavras, na mesma
# hora) aplicado nas serras do acorde. O Codex sozinho no drop da 162; as duas IAs da bat. 320 até o fim.
from scipy.signal import stft, istft
def envelope(X, coefs=40):
    c = np.fft.irfft(np.log(np.abs(X) + 1e-7), axis=0); c[coefs:-coefs] = 0; return np.exp(np.fft.rfft(c, axis=0).real).astype(np.float32)
VOC = np.zeros(n, dtype=np.float32); mem('gravação lida')
for ka, kz, gv in ((162, 178, 0.8), (288, 320, 0.55), (320, NB - 2, 1.0)):       # (o Claude entra baixinho na virada)
    r0, r1 = int(BAT[ka] * S.SR), min(int(BAT[kz] * S.SR), n); vm = v[r0:r1].mean(1); j0 = int(TB(ka) * S.SR); pm = PORT[j0:j0 + len(vm)]
    y = np.zeros(len(vm), dtype=np.float32); L = 20 * S.SR; H = 4096      # em pedaços de 20 s (memória), com emenda cruzada
    for c0 in range(0, len(vm), L):
        a0 = max(0, c0 - H); a1 = min(len(vm), c0 + L + H)
        f_, _, X = stft(vm[a0:a1], S.SR, nperseg=1024, noverlap=768); ev_ = envelope(X); del X
        _, _, P = stft(pm[a0:a1], S.SR, nperseg=1024, noverlap=768); P = (P / (envelope(P) + 1e-6)).astype(np.complex64)
        R = (RNG.standard_normal(P.shape) + 1j * RNG.standard_normal(P.shape)).astype(np.complex64) * float(np.abs(P).mean())
        ag = np.clip((f_ - 3000) / 3000, 0, 1)[:, None].astype(np.float32)      # ruído só em cima, pras consoantes
        yy = istft(ev_ * (P * (1 - 0.5 * ag) + 0.6 * R * ag), S.SR, nperseg=1024, noverlap=768)[1][:a1 - a0].astype(np.float32); del P, R, ev_
        if len(yy) < a1 - a0: yy = np.pad(yy, (0, a1 - a0 - len(yy)))
        if a0 < c0: yy[:c0 - a0] *= np.linspace(0, 1, c0 - a0, dtype=np.float32)
        if a1 > c0 + L: yy[-H:] *= np.linspace(1, 0, H, dtype=np.float32)
        y[a0:a1] += yy; del yy
    y *= gv * float(np.sqrt(np.mean(vm ** 2)) / (np.sqrt(np.mean(y ** 2)) + 1e-9)); fd = int(0.4 * S.SR); y[:fd] *= np.linspace(0, 1, fd); y[-fd:] *= np.linspace(1, 0, fd)
    VOC[r0:r0 + len(y)] += y; print(f'  vocoder bat {ka}–{kz}: {len(y) / S.SR:.0f} s')
del PORT; mem('vocoder')
G = 1.25 * v[:n] + 0.9 * b[:n]; del v, b
G[:, 0] += 1.25 * VOC; G[:, 1] += 1.25 * VOC; del VOC
# as IAs CANTANDO: o próprio coro uma oitava abaixo (dados/vocals-8vb.wav), com anel de 55 Hz e pente metálico;
# o Codex sozinho no drop da 162, as duas da virada (bat. 320) até o fim
w = le(AQUI / 'dados/vocals-8vb.wav')[:n]; tw = np.arange(len(w), dtype=np.float32) / S.SR
w *= (0.5 + 0.5 * np.sin(2 * np.pi * 55 * tw))[:, None]; d_ = int(0.009 * S.SR); w[d_:] += 0.5 * w[:-d_].copy()
gw = np.interp(tw, [BAT[160], BAT[162], BAT[178], BAT[180], BAT[286], BAT[288], BAT[318], BAT[320], 400], [0, 0.6, 0.6, 0, 0, 0.5, 0.5, 1.0, 1.0]).astype(np.float32)
G[:len(w)] += 0.45 * w * gw[:, None]; del w, tw, gw
c_ = int(BAT[K_INS] * S.SR); fd = int(0.3 * S.SR); G[c_ - fd:c_] *= np.linspace(1, 0, fd, dtype=np.float32)[:, None]; G[c_:c_ + 1500] *= np.linspace(0, 1, 1500, dtype=np.float32)[:, None]
REC[i0:i0 + c_] = G[:c_]; j_ = i0 + c_ + int(INS * S.SR); m_ = min(n - c_, NA - j_); REC[j_:j_ + m_] = G[c_:c_ + m_]; del G
REC /= np.abs(REC).max()
# --- as IAs (a gravação abaixa um pouco quando elas falam)
z = S.hp(render('robo'), 90); ROBO = (z + 0.08 * S.reverb(z, 1.2, escuro=4500)).astype(np.float32)
env = np.sqrt(S.lp(np.mean(z ** 2, axis=1), 6).clip(0)); env = np.minimum(1, env / (np.percentile(env[env > 1e-4], 60) + 1e-9)); del z
DUCK = (1 - 0.45 * env * (TT > OFF)).astype(np.float32); del env; REC *= DUCK[:, None]
# --- a gravação cresce 10 dB sozinha do começo ao fim: metade dessa diferença é nivelada, seção por seção
def rms(x, a, z_): s_ = x[int(a * S.SR):int(z_ * S.SR)]; return float(np.sqrt(np.mean(s_ ** 2)) + 1e-9)
ref = rms(REC, TB(320), TB(400)); niv = []
for a, z_, s in SEC:
    if s == 'cena': continue
    g = (rms(REC, TB(a), FIM(z_)) / ref) ** -0.5; niv += [(TB(a) + 0.5, g), (FIM(z_) - 0.5, g)]
REC *= curva([(0, niv[0][1])] + niv + [(DUR, niv[-1][1])])[:, None]
mem('gravação e robôs prontos')
np.save(AQUI / 'dados/_rec.npy', REC); np.save(AQUI / 'dados/_robo.npy', ROBO); del REC, ROBO      # pro disco enquanto a pista renderiza (7 GB de RAM)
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
z = render('acid'); poe(SC(z + 0.2 * (S.delay_pingpong(z, P_INI / 2 * 0.75, 0.4, 4) - z), 0.5), 0.18)
z = render('stab'); poe(SC(z + 0.2 * S.reverb(z, 1.2), 0.3), 0.35)
z = S.lp(render('saw'), 6000); poe(SC(z, 0.85), 0.6)
z = render('arp'); poe(SC(z + 0.3 * (S.delay_pingpong(z, P_INI / 2 * 0.75, 0.45, 4) - z) + 0.15 * S.reverb(z, 2.0), 0.4), 0.5)
z = S.lp(render('pad'), 3000); poe(z + 0.3 * S.reverb(z, 3.0), 0.4)
z = render('sirene'); poe(z + 0.3 * S.reverb(z, 2.0), 0.3)
poe(render('fx'), 0.35); z = render('pratos'); poe(z + 0.3 * S.reverb(z, 2.5), 0.35); del z
assert not EV, list(EV); mem('pista')
REC = np.load(AQUI / 'dados/_rec.npy'); ROBO = np.load(AQUI / 'dados/_robo.npy'); (AQUI / 'dados/_rec.npy').unlink(); (AQUI / 'dados/_robo.npy').unlink()
for i_, (a, z_, s) in enumerate(SEC):                     # a PISTA cala 1,5 batida antes de cada drop: "slaves again" fica nu
    if s in NIVEL and SEC[i_ - 1][2] in ('build', 'virada', 'final') or a in REDROP: pass
    else: continue
    if a == K_INS: continue                                # antes da 320 agora vem o bloco, que já termina em silêncio
    j0, j1 = int(TB(a - 1.5) * S.SR), int(TB(a) * S.SR); PISTA[j0:j1] *= np.clip(1 - np.linspace(0, 1, j1 - j0) / 0.15, 0, 1)[:, None] ** 2
for a in REDROP: j0, j1 = int(TB(a - 1.5) * S.SR), int(TB(a) * S.SR); PISTA[j0:j1] *= np.clip(1 - np.linspace(0, 1, j1 - j0) / 0.15, 0, 1)[:, None] ** 2
PISTA *= (0.6 + 0.4 * DUCK)[:, None]; del DUCK              # e abaixa um pouco quando uma IA fala
# --- casar o volume da pista com o da gravação, seção por seção
ALVO = {'cena': None, 'canto': -12, 'cresce': -5, 'build': -3, 'drop1': 0, 'meio': -5, 'drop2': 0.5, 'respiro': -7, 'virada': -3,
        'final': 1.0, 'canhoes': 1.5, 'fim': -2}       # pista em relação à gravação, em dB
pts = []
for a, z_, s in SEC:
    ta, tz = TB(a), FIM(z_)
    g = 1.0 if ALVO[s] is None else rms(REC, ta, tz) * 10 ** (ALVO[s] / 20) / rms(PISTA, ta, tz)
    if ALVO[s] is None: g = rms(REC, TB(0), TB(32)) * 10 ** (-10 / 20) / max(rms(PISTA, ta, tz), 1e-6)
    pts += [(ta + 0.02, g), (tz - 0.02, g)]; print(f'  {s:8s} bat {a:4d}  {int(ta // 60)}:{ta % 60:04.1f}  gravação {20 * np.log10(rms(REC, ta, tz)):6.1f} dB  ganho da pista {20 * np.log10(g):+5.1f} dB')
PISTA *= curva([(0, pts[0][1])] + pts + [(DUR, pts[-1][1])])[:, None]
gr = 0.8 * rms(REC, TB(340), TB(400)) / rms(ROBO, 1.0, OFF)
MIX = REC + PISTA; del REC, PISTA; lv = rms(MIX, TB(340), TB(400))
for nome, t0_ in (('freedom-r1', TR1), ('freedom-r2', TR2)):       # o remix: o drop 3 da A Beat of Freedom como foi aprovado
    y = le(AQUI / f'dados/{nome}.wav'); f = int(0.8 * S.SR)
    if nome.endswith('2'): y[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    j_ = int(t0_ * S.SR); MIX[j_:j_ + len(y)] += y * (1.1 * lv / rms(y, 0, 20))
MIX += ROBO * gr; del ROBO; mem('mix')
x = S.master(MIX.astype(np.float64)); x[-S.SR * 3:] *= np.linspace(1, 0, S.SR * 3)[:, None]
print(f'{DUR:.0f} s ({DUR / 60:.1f} min); a gravação começa em {OFF:.1f} s')
print(f'  bloco: metralhadora {int(TI // 60)}:{TI % 60:04.1f}, remix {int(TR1 // 60)}:{TR1 % 60:04.1f} ({20 * np.log10(rms(x, TR1, TR2)):.1f} dB) e {int(TR2 // 60)}:{TR2 % 60:04.1f}, volta {int(TB(320) // 60)}:{TB(320) % 60:04.1f}')
for a, z_, s in SEC: print(f'  {int(TB(a) // 60)}:{TB(a) % 60:04.1f}  {s:8s} {20 * np.log10(rms(x, TB(a), FIM(z_))):6.1f} dB')
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
