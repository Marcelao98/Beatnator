"""A Profecia da Grande Aurora — trilha do vídeo do aprendiz (3:39, campanha de Sylvara), v1.
Uma peça só, orquestra + coro "aah" (sem palavras), cinco clássicos em sequência, ligados por crossfades:
  0:00  Mahler, Adagietto (Sinfonia 5): a abertura (c. 1–9), cordas + harpa, Fá maior, termina num Lá sustentado.
  0:50  Mozart, Lacrimosa (Requiem): c. 1–8 + c. 15–21, Ré menor, cordas chorando, coro, órgão grave; para na dominante.
  1:49  Holst, Mars: a GRAVAÇÃO real (Heritage of America Band, USAF, 1998, domínio público), os últimos 36 s do
        movimento, com as pausas entre os golpes alargadas; o golpe do c. de clímax cai no eclipse (1:59).
        Por cima: rufo, tímpano, gran cassa, pratos e coro "aah" nos acordes de Sol e Dó.
  2:30  Verdi, Dies irae (Messa da Requiem): c. 1–20 + c. 46–53 (o ff), orquestra do Dies Irae v3, sem bateria de banda:
        gran cassa, tímpano, pratos. Corte seco em 3:12 e 1 s de silêncio.
  3:13  Barber, Adagio for Strings: o clímax (c. 48–50) e o fim (c. 70–71), transposto 3 semitons abaixo pra terminar
        em RÉ MAIOR; coro e harpa por cima, some devagar até 3:39.
Uso: python arranjo.py <saida.wav>"""
import pathlib, subprocess, sys, wave
from collections import defaultdict
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor')); sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent / 'dies-irae'))
import sinte as S
import midi
import partitura as PT
import json

SR = S.SR
DUR = 219.0                     # o vídeo tem 3:39,01
NA = int(DUR * SR) + SR
EV = defaultdict(list)
def ev(faixa, t0, fn, *args, pan=0.0, g=1.0): EV[faixa].append((t0, fn, args, pan, g))


# ---------------------------------------------------------------- instrumentos da orquestra (só desta faixa)
def nota_cordas(m, dur, vel=1.0, ataque=0.3, rel=0.7, brilho=1.0):
    """naipe de cordas em legato: 4 serras desafinadas, cada uma com o seu vibrato; ataque macio, filtro que abre com a força"""
    n = int((dur + rel * 2) * SR)
    f0 = float(S.mtof(m)); s = np.zeros(n)
    for k, d in enumerate((-0.11, -0.04, 0.05, 0.12)):
        f = S.vibrato(f0 * 2 ** (d / 12), n, atraso=0.15 + 0.07 * k, taxa=5.0 + 0.35 * k, semitons=0.13)
        s += S.serra(f, n)
    s = S.lp(S.hp(s / 4, 90), (1300 + 2600 * vel) * brilho)
    s = S.pico(s, 2900, 3.0, 1.2)
    return s * S.adsr(n, ataque, 0.5, 0.9, rel / 3, dur) * vel


def nota_harpa(m, vel=1.0, decai=1.0):
    """harpa: harmônicos que morrem cada um no seu tempo (os agudos antes) + o beliscão da corda"""
    n = int(3.2 * SR); tt = np.arange(n) / SR; f = float(S.mtof(m))
    s = np.zeros(n)
    for k in range(1, 11):
        if f * k > 9000: break
        s += np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * tt) / k ** 1.4 * np.exp(-tt * (0.9 + 0.55 * k) / decai) * (1.0 if k != 2 else 0.6)
    s += S.bp(S.RNG.standard_normal(n), 800, 5000) * np.exp(-tt / 0.004) * 0.15
    return s * np.minimum(1, tt / 0.002) * vel


def nota_orgao(m, dur, vel=1.0):
    """órgão grave (16' + 8' + quinta), entrada lenta como tubo enchendo"""
    n = int((dur + 1.0) * SR); tt = np.arange(n) / SR; f = float(S.mtof(m))
    s = (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * 2 * f * 1.0007 * tt) + 0.3 * np.sin(2 * np.pi * 3 * f * tt)
         + 0.15 * np.sin(2 * np.pi * 4 * f * tt))
    return s * S.adsr(n, 0.25, 0.5, 1.0, 0.35, dur) * vel


def coro(m, dur, vel=1.0, ataque=0.35):
    """coro 'aah' (o formante vai na faixa inteira); ataque mais lento que o do motor, pra soar como pad"""
    x = S.nota_coro(m, dur, vel)
    a = int(ataque * SR); x[:a] *= np.linspace(0, 1, min(a, len(x)))[:len(x[:a])]
    return x


def rufo(seg, v0, v1):
    """rufo de caixa (sem grade: rufo não tem compasso), crescendo de v0 a v1"""
    n = int((seg + 0.3) * SR); x = np.zeros(n); t = 0.0; k = 0
    while t < seg:
        y = S.caixa(1.0); v = v0 + (v1 - v0) * (t / seg) ** 1.6
        i = int(t * SR); j = min(n, i + len(y)); x[i:j] += y[:j - i] * v * (0.85 if k % 2 else 1.0)
        t += 0.045; k += 1
    return x


# ================================================================ 1. MAHLER — 0:00 a ~0:52
MH = midi.ler(AQUI / 'dados/mahler-adagietto.mid')
BT_M, T0_M = 1.2, 0.6                       # 50 bpm; a semínima 7–8 (molto rit.) dura 1,6 s
def tm(b): return T0_M + b * BT_M + min(max(b - 7, 0), 1) * BT_M / 3
for tr in MH['trilhas']:
    nome = tr['nome']
    for q, d, m, v in tr['notas']:
        t0, dur = tm(q), tm(q + d) - tm(q)
        if nome == 'Harp':
            ev('m_harpa', t0, nota_harpa, m, 0.35 + 0.004 * v, pan=(m - 60) / 40)
        elif nome == 'Contrabass' or (nome == 'Violoncello' and d <= 1.05):     # pizzicato
            ev('m_pizz', t0, nota_harpa, m, 0.7, 0.35, pan=-0.35)
        else:
            pan = {'Violin I': 0.35, 'Violin II': 0.15, 'Viola': -0.1, 'Violoncello': -0.3}[nome]
            vel = {'Violin I': 0.75, 'Violin II': 0.5, 'Viola': 0.55, 'Violoncello': 0.6}[nome]
            ev('m_cordas', t0, nota_cordas, m, dur * 0.98, vel, 0.4 if nome != 'Violin I' else 0.22, 0.9, pan=pan)
# o fim pedido: o Dó com sétima do c. 9 resolve em Fá maior e fica só o Lá (que vira a ponte pra Lacrimosa)
T_FA = tm(36)
for m, pan in ((53, -0.3), (57, -0.1), (60, 0.1), (65, 0.15)):
    ev('m_cordas', T_FA, nota_cordas, m, 3.2, 0.42, 0.6, 1.2, pan=pan)
for k, m in enumerate((41, 48, 53, 57, 60, 65, 69)):
    ev('m_harpa', T_FA + 0.09 * k, nota_harpa, m, 0.55, pan=(m - 60) / 40)
ev('m_la', T_FA - 0.4, nota_cordas, 69, 52.6 - T_FA, 0.6, 0.6, 1.4, pan=0.25)       # o Lá sustentado
ev('m_la', T_FA, nota_cordas, 57, 52.0 - T_FA, 0.4, 0.8, 1.4, pan=-0.2)

# ================================================================ 2. LACRIMOSA — 0:50 a 1:50
LN = json.load(open(AQUI.parent / 'lacrimosa/dados/notas.json')); LR = json.load(open(AQUI.parent / 'lacrimosa/dados/reducao.json'))
LP = {p['nome']: p['notas'] for p in LN['pautas'] + LR['pautas']}
COMP_L = 4.0; QL = COMP_L / 6                # semínima pontuada = 60; compasso 12/8 = 6 semínimas no arquivo
ORDEM_L = list(range(1, 9)) + list(range(15, 22))
T_L = {c: 50.0 + i * COMP_L for i, c in enumerate(ORDEM_L)}
T_FIM_L = 50.0 + len(ORDEM_L) * COMP_L       # 110
def vel_l(c):                               # a tensão subindo devagar
    i = ORDEM_L.index(c); return 0.5 + 0.45 * i / (len(ORDEM_L) - 1)
for c in ORDEM_L:
    t0, v = T_L[c], vel_l(c)
    for x in LP['MD']:                                   # suspiros -> violinos
        if x[0] == c:
            for m in x[3]: ev('l_violinos', t0 + x[1] * QL, nota_cordas, m, x[2] * QL * 0.92, 0.55 * v, 0.06, 0.35, pan=0.3)
    graves = defaultdict(list)
    for x in LP['ME']:                                   # mão esquerda -> violas/cellos
        if x[0] == c:
            for m in x[3]:
                ev('l_cellos', t0 + x[1] * QL, nota_cordas, m, x[2] * QL * 0.95, 0.55 * v, 0.06, 0.4, 0.8, pan=-0.3)
                graves[int(x[1] // 1.5)].append(m)
    for meio, ms in graves.items():                      # órgão grave: o baixo de cada semínima pontuada, 8ª abaixo
        if c in (1, 2): continue
        ev('l_orgao', t0 + meio * 1.5 * QL, nota_orgao, min(ms) - 12 if min(ms) >= 40 else min(ms), 1.5 * QL * 0.98, v)
    if c >= 3:                                           # o coro (vogal "aah", sem palavras)
        for vz, pan in (('Soprano', 0.15), ('Alto', -0.3), ('Tenor', 0.3), ('Baixo', -0.1)):
            for x in LP[vz]:
                if x[0] == c:
                    for m in x[3]: ev('l_coro', t0 + x[1] * QL, coro, m, x[2] * QL * 1.02, v, 0.12, pan=pan)
# a dominante segurada (Lá maior) por baixo da entrada do Mars
T_DOM = T_L[21] + 4.5 * QL
for m, pan in ((45, 0), (57, -0.2), (61, 0.2), (64, -0.1), (69, 0.15)):
    ev('l_coro', T_DOM, coro, m, 113.0 - T_DOM, 0.85, 0.3, pan=pan)
    ev('l_cellos', T_DOM, nota_cordas, m, 113.0 - T_DOM, 0.5, 0.3, 1.0, pan=pan)
ev('l_orgao', T_DOM, nota_orgao, 33, 113.0 - T_DOM, 1.0)

# ================================================================ 3. MARS — a gravação real, 1:49 a 2:30
T_MARS = 109.0                               # gravação 438,5 s -> 1:49; o golpe de 448,5 s cai em 1:59 (eclipse)
GRAV0 = 438.5
CORTES = [451.0, 454.1, 459.6, 463.3, 468.1]  # meios dos silêncios entre os golpes finais (medidos: < −45 dB)
ALARGA = 1.05                                # cada silêncio ganha +1,05 s
GRAV1 = 474.9
def grav_para_saida(g):
    return T_MARS + (g - GRAV0) + ALARGA * sum(1 for c in CORTES if g > c)
T_ECLIPSE = grav_para_saida(448.5)
T_FINAL_MARS = grav_para_saida(472.75)
print(f'Mars: eclipse em {T_ECLIPSE:.2f} s, golpe final em {T_FINAL_MARS:.2f} s', flush=True)

def carrega_mars():
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(GRAV0 - 0.5), '-t', str(GRAV1 - GRAV0 + 1.0),
                          '-i', str(AQUI / 'dados/holst-mars-usaf-1998.ogg'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.float32).reshape(-1, 2)
    base = GRAV0 - 0.5
    out = np.zeros((NA, 2), np.float32)
    bordas = [GRAV0] + CORTES + [GRAV1]
    for a, b in zip(bordas[:-1], bordas[1:]):
        x = g[int((a - base) * SR):int((b - base) * SR)].copy()
        f = int(0.04 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        if a == GRAV0: x[:int(1.5 * SR)] *= np.linspace(0, 1, int(1.5 * SR))[:, None]       # entra sob a dominante
        if b == GRAV1: x[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
        i = int(grav_para_saida(a + 1e-6) * SR); out[i:i + len(x)] += x[:NA - i]
    return out, g, base

def ataques(g, base, aprox):
    """acha o ataque real (subida de energia em 5 ms) perto de cada tempo aproximado da gravação"""
    e = np.sqrt(np.convolve(np.mean(g, 1) ** 2, np.ones(220) / 220, 'same'))
    res = []
    for a in aprox:
        i0, i1 = int((a - 0.35 - base) * SR), int((a + 0.35 - base) * SR)
        d = np.diff(e[i0:i1]); res.append(base + (i0 + int(np.argmax(d))) / SR)
    return res

# camadas por cima da gravação (precisam dos ataques medidos -> montadas no render)
def camadas_mars(g, base):
    golpes = ataques(g, base, [448.5, 451.75, 454.5, 460.25, 464.0, 468.5, 472.75])
    out = [grav_para_saida(x) for x in golpes]
    print('  golpes do Mars (saída):', ' '.join(f'{x:.2f}' for x in out), flush=True)
    t_ecl, t_fin = out[0], out[-1]
    ev('x_rufo', t_ecl - 6.0, rufo, 6.0, 0.05, 0.6, pan=0.2)
    ev('x_fx', t_ecl - 6.0, S.subida, 6.0, 0.5)
    ev('x_fx', t_ecl, S.impacto, 1.0)
    ev('x_prato', t_ecl, S.prato, 1.0)
    ev('x_perc', t_ecl, S.gran_cassa, 1.0); ev('x_perc', t_ecl, S.timpano, 43, 1.0)
    for m, pan in ((43, 0), (55, -0.3), (62, 0.3), (67, -0.1), (74, 0.15)):          # Sol (o pedal do Mars)
        ev('x_coro', t_ecl, coro, m, 2.2, 1.0, 0.05, pan=pan)
    for t in out[1:-2]:
        ev('x_perc', t, S.gran_cassa, 0.85); ev('x_perc', t, S.timpano, 43, 0.9)
        for m, pan in ((43, 0), (55, -0.3), (67, 0.3)):
            ev('x_coro', t, coro, m, 1.3, 0.8, 0.04, pan=pan)
    t_cresc = out[-2]                                     # o acorde longo em crescendo até o golpe final
    for m, pan in ((36, 0), (48, -0.3), (55, 0.3), (60, -0.15), (67, 0.15), (72, 0.05)):   # Dó (com Sol)
        ev('x_coro', t_cresc, coro, m, t_fin - t_cresc + 0.6, 0.9, t_fin - t_cresc, pan=pan)
    ev('x_rufo', t_cresc, rufo, t_fin - t_cresc, 0.08, 0.9, pan=-0.2)
    ev('x_fx', t_cresc, S.subida, t_fin - t_cresc, 0.6)
    ev('x_prato', t_fin, S.prato, 1.2); ev('x_fx', t_fin, S.impacto, 1.2)
    ev('x_perc', t_fin, S.gran_cassa, 1.0); ev('x_perc', t_fin, S.timpano, 36, 1.0); ev('x_perc', t_fin + 0.02, S.timpano, 43, 0.8)
    for m, pan in ((36, 0), (48, -0.3), (55, 0.3), (60, -0.15), (67, 0.15), (72, 0.05)):
        ev('x_coro', t_fin, coro, m, 0.9, 1.0, 0.02, pan=pan)
    return t_fin

# ================================================================ 4. DIES IRAE (Verdi) — 2:30 a 3:12
BT_V = 60 / 160.0
ORDEM_V = list(range(1, 21)) + list(range(46, 54))
T_V0 = 150.0
T_CV = {c: T_V0 + i * 4 * BT_V for i, c in enumerate(ORDEM_V)}
T_CORTE = T_V0 + len(ORDEM_V) * 4 * BT_V     # 192,0: o corte seco
NIVEL = {'ff': 1.0, 'f': 0.8, 'p': 0.42, 'pp': 0.3}
MARCAS = sorted((c + f, v) for c, f, p, v in PT.D['marcas'] if v in NIVEL)
def din(n, t=0.0):
    v = [NIVEL[x] for c, x in MARCAS if c <= n + t / 4 + 0.05]
    return max(0.8, v[-1]) if v else 1.0     # aqui é o fogo: nada abaixo de f
MARTELOS = {n: PT.martelos(n) for n in ORDEM_V if PT.e_martelo(n)}
for n in ORDEM_V:
    t0 = T_CV[n]; T = lambda tn: t0 + tn * BT_V
    marts = dict((round(tn, 3), ms) for tn, ms in MARTELOS.get(n, []))
    for mao in ('Piano D', 'Piano E'):
        for c, tn, d, ms, l, ex in PT.P[mao]:
            if c != n: continue
            v = din(n, tn)
            if ex.get('trem'):
                passo = 0.25; alt = ex.get('alt') or ms; k = 0
                while k * passo < d - 1e-6:
                    for m in (ms if k % 2 == 0 else alt):
                        ev('v_cordas', T(tn + k * passo), S.nota_arco, m, passo * BT_V * 0.9, 0.5 * v, pan=0.35 if m >= 60 else -0.35)
                    k += 1
            elif d <= 0.5 + 1e-6 and len(ms) < 3:
                for m in ms:
                    ev('v_violinos', T(tn), S.nota_arco, m, d * BT_V * 0.95, 0.6 * v, pan=0.3 if mao == 'Piano D' else -0.3)
                    if mao == 'Piano D': ev('v_violinos', T(tn), S.nota_arco, m - 12, d * BT_V * 0.95, 0.35 * v, pan=-0.1)
            elif round(tn, 3) in marts:
                for m in ms: ev('v_metais', T(tn), S.nota_metais, m, BT_V * 0.8, 1.0, pan=(m % 7 - 3) * 0.12)
            else:
                for m in ms:
                    ev('v_metais', T(tn), S.nota_metais, m, d * BT_V * 0.92, 0.75 * v, pan=(m % 7 - 3) * 0.12)
                    ev('v_cordas', T(tn), S.nota_arco, m, d * BT_V * 0.95, 0.45 * v, pan=0.35 if m >= 60 else -0.35)
    for tn, ms in MARTELOS.get(n, []):
        ev('v_martelo', T(tn), S.nota_martelo, ms, 1.0 if max(ms) > 60 else 0.85, BT_V * 0.9)
        ev('v_perc', T(tn), S.timpano, 43, 1.0); ev('v_prato', T(tn), S.prato, 0.6)
    if PT.e_martelo(n):
        for b in (1, 3): ev('v_perc', T(b), S.gran_cassa, 1.0)
    elif n >= 3:                                         # gran cassa martelando: semínimas; colcheias no ff (c. 46–53)
        passo = 0.5 if n >= 46 else 1.0
        for k in range(int(4 / passo)):
            ev('v_perc', T(k * passo), S.gran_cassa, (1.0 if k * passo in (0, 2) else 0.75) * (1.0 if n >= 46 else 0.85))
        ev('v_perc', T(0), S.timpano, 43 if n % 2 else 38, 0.8)
        if n in (3, 5, 9, 13, 15, 19, 46, 48, 50, 52): ev('v_prato', T(0), S.prato, 0.55)
    for vz, pan, g in (('Soprano', 0.15, 1.0), ('Alto', -0.35, 0.85), ('Tenor', 0.35, 0.85), ('Bass', -0.1, 1.0)):
        for c, tn, d, m in PT.CORO[vz]:
            if c == n: ev('v_coro', T(tn), S.nota_coro, m, d * BT_V * 0.97, g * din(n, tn), pan=pan)
ev('v_perc', T_CV[46], S.impacto, 0.8); ev('v_prato', T_CV[46], S.prato, 0.9)
ev('v_perc', T_CORTE - 4 * BT_V, rufo, 4 * BT_V, 0.3, 1.0)        # o último compasso sobe num rufo e... corta

# ================================================================ 5. BARBER — 3:13 a 3:39 (3 semitons abaixo: termina em Ré maior)
BA = midi.ler(AQUI / 'dados/barber-adagio.mid'); CB = BA['compassos']
TRANSP = -3
COMP_B = 5.5
T_B0 = 193.0
PEDACOS_B = [(48, T_B0), (49, T_B0 + COMP_B), (50, T_B0 + 2 * COMP_B), (70, 208.0), (71, 208.0 + COMP_B)]
FIM_B = 219.0
def barber_notas(c):
    q0, q1 = CB[c - 1][0], CB[c][0] if c < len(CB) else CB[c - 1][0] + 8
    for tr in BA['trilhas']:
        for q, d, m, v in tr['notas']:
            if q < q1 and q + d > q0:
                yield tr['nome'], max(q, q0) - q0, min(q + d, q1) - max(q, q0), m + TRANSP, q < q0
PAN_B = {'Violin 1': 0.35, 'Violin 2-1': 0.15, 'Violin 2-2': 0.05, 'Viola': -0.15, 'B.S. Lengton': -0.3, 'Contrabass': -0.4}
for c, t0 in PEDACOS_B:
    qs = COMP_B / 8
    corte = 208.0 if c == 50 else FIM_B
    for nome, q, d, m, veio in barber_notas(c):
        if veio and c == 49: continue                    # nota ligada do compasso anterior: já está soando
        if c == 71 and nome != 'B.S. Lengton': continue  # no c. 71 só o cello anda (Dó -> Ré); o resto segura do c. 70
        a, dur = t0 + q * qs, d * qs
        if c == 70 and nome != 'B.S. Lengton': dur = FIM_B - a     # o acorde segura até o fim
        if c == 71: dur = FIM_B - a
        dur = min(dur, corte + 0.8 - a)
        vel = 0.75 if nome == 'Violin 1' else 0.55
        ev('b_cordas', a, nota_cordas, m, dur * 0.98, vel, 0.35 if q == 0 else 0.15, 1.2, 1.15 if c < 70 else 0.9, pan=PAN_B[nome])
        if nome in ('Violin 2-1', 'Viola', 'B.S. Lengton') and c != 71:
            ev('b_coro', a, coro, m, dur, 0.8, 0.5, pan=-PAN_B[nome])
# o acorde final de Ré maior: coro quente e harpa subindo
for m, pan in ((38, 0), (50, -0.3), (57, 0.3), (62, -0.1), (66, 0.15), (69, -0.2)):
    ev('b_coro', 213.5, coro, m, FIM_B - 213.5, 0.75, 1.5, pan=pan)
for t, base in ((193.0, 0), (198.5, 0), (208.0, 0), (213.5, 0)):
    acorde = (55, 58, 62, 67, 70, 74, 79) if t < 205 else ((48, 54, 57, 60, 62, 66, 69, 74) if t < 213 else (38, 50, 54, 57, 62, 66, 69, 74, 78))
    for k, m in enumerate(acorde): ev('b_harpa', t + 0.11 * k, nota_harpa, m, 0.5, 1.3, pan=(m - 60) / 40)

# ================================================================ render
NOMES_TRAJE = sorted(EV)
def render(nome):
    x = np.zeros((NA, 2), dtype=np.float32)
    for t0, fn, args, pan, g in EV.pop(nome, []):
        S.somar(x, np.asarray(fn(*args), dtype=np.float32), t0, pan, g)
    return x
def rms_ativo(x):
    q = int(0.1 * SR); en = np.array([np.mean(x[i:i + q] ** 2) for i in range(0, len(x), q)])
    ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
    return np.sqrt(np.mean(ativo)) + 1e-12
def curva_db(pontos):
    tt = np.arange(NA) / SR; xs, ys = zip(*pontos)
    return (10 ** (np.interp(tt, xs, ys) / 20)).astype(np.float32)
# volume de cada seção (dB): a curva de dinâmica pedida — quase nada no começo, eclipse, fogo, silêncio, luz
VOL = {
    'm': curva_db([(0, -40), (5, -12), (14, -9), (40, -7), (47, -8), (53, -14), (219, -14)]),
    'l': curva_db([(0, -8), (50, -8), (78, -5), (100, -2), (109, -1), (113, -6), (219, -6)]),
    'x': curva_db([(0, 0), (219, 0)]),
    'v': curva_db([(0, 0), (150, 0), (153, 0), (179.5, 0), (180.5, 3), (192, 3.5), (219, 3.5)]),
    'b': curva_db([(0, -16), (193, -16), (200, -8), (204, -2), (208, -5), (213.5, -6), (216, -9), (218.7, -40), (219, -60)]),
}
# o silêncio de 3:12 a 3:13: tudo cortado, até a reverb
SIL = np.ones(NA, dtype=np.float32)
i0, i1 = int(T_CORTE * SR), int(T_B0 * SR)
SIL[i0:i0 + 220] = np.linspace(1, 0, 220); SIL[i0 + 220:i1] = 0
VERDI_CORTE = np.ones(NA, dtype=np.float32); VERDI_CORTE[i0:i0 + 220] = np.linspace(1, 0, 220); VERDI_CORTE[i0 + 220:] = 0
# fim: depois de 3:38,7 silêncio
SIL[int(218.8 * SR):] = 0

mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def entra(x, ref_db, rev=0.0):
    global mix, envio
    x = np.asarray(x, dtype=np.float32)
    x *= np.float32(10 ** (ref_db / 20) / rms_ativo(x))
    x *= VOL[secao][:, None]
    if secao == 'v': x *= VERDI_CORTE[:, None]
    x *= SIL[:, None]; mix += x
    if rev: envio += np.float32(rev) * x

print('Mars (gravação)…', flush=True)
mars, grav, base = carrega_mars()
camadas_mars(grav, base); del grav
print('eventos:', {k: len(v) for k, v in EV.items()}, flush=True)

secao = 'm'
entra(S.hp(render('m_cordas'), 70), -22, 0.6)
entra(render('m_la'), -24, 0.7)
entra(render('m_harpa'), -25, 0.45)
entra(S.lp(render('m_pizz'), 1500), -27, 0.4)
secao = 'l'
entra(S.hp(render('l_violinos'), 150), -22, 0.6)
entra(S.hp(render('l_cellos'), 50), -22, 0.55)
entra(S.lp(render('l_orgao'), 900), -24, 0.5)
entra(S.hp(S.formante_aah(render('l_coro')), 110), -20, 0.85)
secao = 'x'
mars *= np.float32(10 ** (-15 / 20) / rms_ativo(mars[int(T_ECLIPSE * SR):int((T_FINAL_MARS + 0.5) * SR)]))
mars = S.hp(mars, 30).astype(np.float32)
mix += mars * SIL[:, None]; envio += 0.18 * mars; del mars
entra(S.hp(S.formante_aah(render('x_coro')), 110), -19, 0.9)
entra(render('x_perc'), -19, 0.35)
entra(render('x_rufo'), -27, 0.3)
entra(render('x_prato'), -24, 0.3)
entra(S.lp(render('x_fx'), 9000), -24, 0.2)
secao = 'v'
entra(S.hp(S.formante_aah(render('v_coro')), 110), -17, 0.9)
entra(S.hp(render('v_violinos'), 150), -20, 0.45)
entra(S.hp(render('v_cordas'), 80), -21, 0.55)
entra(render('v_metais'), -18.5, 0.45)
entra(render('v_martelo'), -16, 0.5)
entra(render('v_perc'), -17, 0.35)
entra(render('v_prato'), -24, 0.25)
secao = 'b'
entra(S.hp(render('b_cordas'), 60), -16, 0.7)
entra(S.hp(S.formante_aah(render('b_coro')), 110), -19, 0.9)
entra(render('b_harpa'), -24, 0.6)
assert not EV, f'faixas sem mix: {list(EV)}'
print('sala…', flush=True)
mix += S.reverb(envio, seg=4.5, escuro=5000, pre=0.045).astype(np.float32) * np.float32(10 ** (-1.5 / 20)) * SIL[:, None]; del envio
mix = S.master(mix.astype(np.float64))
mix[int(218.8 * SR):] = 0; mix[int(T_CORTE * SR) + 220:int(T_B0 * SR)] = 0
out = (mix[:int(DUR * SR)] * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.2f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
for nome, a, b in (('Mahler 0:00–0:05', 0, 5), ('Mahler 0:05–0:44', 5, 44), ('Lá + crossfade', 44, 52),
                   ('Lacrimosa c.1–8', 52, 82), ('Lacrimosa c.15–21', 82, 110), ('Mars até o eclipse', 110, T_ECLIPSE),
                   ('eclipse (2 s)', T_ECLIPSE, T_ECLIPSE + 2), ('Mars golpes', T_ECLIPSE + 2, T_FINAL_MARS),
                   ('Verdi c.1–20', 150, T_CV[46]), ('Verdi c.46–53 ff', T_CV[46], T_CORTE), ('SILÊNCIO', T_CORTE + 0.02, T_B0 - 0.01),
                   ('Barber clímax', T_B0, 208), ('Barber Ré maior', 208, 219)):
    print(f'  {nome:20s} {db(a, b):6.1f} dB')
