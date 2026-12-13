"""Transe dos Macacos — o tema de Donkey Kong Country (David Wise, 1994) como TRANCE PESADO, com voz sinistra em português
e macacos girando de um ouvido pro outro.
As notas do tema foram tiradas por análise da gravação (dados/tema.wav: maior pico por semicolcheia) e conferidas só
por máquina: é uma transcrição aproximada. Nada daquela gravação entra na faixa. Os macacos são recortes de
dados/macacos.wav, na velocidade em que foram gravados.
Forma: caixinha de som a 90 bpm (o tema sozinho, depois com a voz) → 145 bpm: subida → "BEM-VINDO À SELVA" → drop 1
(32 c.) → respiro (16 c.) → subida 2 → drop 2 (32 c., com a 2ª parte do tema e acid) → a caixinha de novo.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys, wave
import numpy as np
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import sinte as S
from fala import falar
SR = S.SR; RNG = np.random.default_rng(1994)

# ---------------------------------------------------------------- o tempo
BL = 60 / 90                                    # a caixinha: 90 bpm, 16 compassos
T0 = 16 * 4 * BL                                # 42,67 s: daqui em diante 145 bpm
B = 60 / 145; BAR = 4 * B
def c(n, tempo=0.0): return T0 + n * BAR + tempo * B          # compasso n (a 145), tempo dentro dele
SUB1, VAO1, DROP1, RESP, SUB2, VAO2, DROP2, FIM = 0, 8, 9, 41, 57, 72, 73, 105
TFIM = c(FIM); TOTAL = TFIM + 4 * 4 * BL + 5
NA = int(TOTAL * SR)

# ---------------------------------------------------------------- as notas
# a abertura (o tema antigo, de fliperama): (compasso, semicolcheia, duração em semicolcheias, nota)
ABERTURA = [(0, 0, 1, 60), (0, 1, 6, 69), (0, 11, 2, 65), (0, 13, 2, 67), (0, 15, 1, 65), (1, 1, 7, 62), (1, 13, 3, 62),
            (2, 1, 6, 70), (2, 11, 2, 67), (2, 13, 2, 69), (2, 15, 1, 67), (3, 1, 1, 60), (3, 2, 3, 64), (3, 6, 4, 60), (3, 12, 4, 64),
            (4, 0, 4, 72), (4, 4, 4, 69), (4, 8, 4, 65), (4, 12, 4, 60), (5, 0, 4, 74), (5, 4, 4, 70), (5, 8, 4, 67), (5, 12, 4, 62),
            (6, 0, 5, 69), (6, 6, 4, 65), (6, 10, 1, 69), (6, 11, 1, 64), (6, 12, 3, 65), (6, 15, 1, 67), (7, 0, 10, 69)]
# o tema da selva, 8 compassos: (tempo, duração em tempos, nota) e o baixo de cada compasso
TEMA_A = [[(0, 2, 81), (2, 2, 77)], [(0, 4, 74)], [(0, 2, 82), (2, 2, 79)], [(0, 4, 76)],
          [(0, 2, 84), (2, .75, 81), (2.75, .25, 82), (3, 1, 84)], [(0, 2, 86), (2, 1, 77), (3, 1, 79)], [(0, 2, 81), (2, 1, 76), (3, 1, 77)], [(0, 1.5, 77), (1.5, 2.5, 74)]]
BAIXO_A = [38, 34, 31, 36, 33, 34, 29, 38]
ACORDE_A = [(62, 65, 69), (58, 62, 65), (55, 58, 62), (60, 64, 67), (57, 60, 64), (58, 62, 65), (53, 57, 60), (62, 65, 69)]
# a segunda parte, 4 compassos
TEMA_B = [[(i * .5, .5, m) for i, m in enumerate((77, 81, 74, 81, 77, 79, 81, 79))], [(0, .5, 79), (.5, .5, 77), (1, 2, 74), (3, .5, 82), (3.5, .5, 81)],
          [(0, 1, 82), (1, .5, 79), (1.5, .5, 81), (2, .5, 80), (2.5, .5, 81), (3, .5, 82), (3.5, .5, 83)], [(0, 1, 84), (1, .5, 82), (1.5, 2.5, 81)]]
BAIXO_B = [38, 34, 31, 36]
ACORDE_B = [(62, 65, 69), (58, 62, 65), (55, 58, 62), (60, 64, 67)]
def no_drop(k, segundo):
    """compasso k (0..31) de um drop → (melodia, baixo, acorde)"""
    if segundo and (k // 8) % 2 == 0: return TEMA_B[k % 4], BAIXO_B[k % 4], ACORDE_B[k % 4]
    return TEMA_A[k % 8], BAIXO_A[k % 8], ACORDE_A[k % 8]
DROPS = [(DROP1, False), (DROP2, True)]
KICKS = [c(d + k, j) for d, _ in DROPS for k in range(32) for j in range(4)] + [c(SUB1 + k, j) for k in range(6) for j in range(4)] + [c(SUB2 + k, j) for k in range(12) for j in range(4)]

# ---------------------------------------------------------------- a mesa
mix = np.zeros((NA, 2), dtype=np.float32); envio = np.zeros_like(mix)
def nova(): return np.zeros((NA + SR, 2), dtype=np.float32)
def poe(dst, x, t, pan=0.0, g=1.0): S.somar(dst, np.asarray(x, dtype=np.float32), t, pan, g)
def sc(x, prof, solta=0.14): return S.sidechain(x, KICKS, prof, solta)
def entra(x, ref_db, rev=0.0):
    """soma a trilha no mix com o volume médio das partes que soam em ref_db"""
    x = np.asarray(x[:NA], dtype=np.float32); p = x[:, 0] ** 2 + x[:, 1] ** 2; ativo = p[p > p.max() * 1e-4]
    x *= np.float32(10 ** (ref_db / 20) / (np.sqrt(ativo.mean() / 2) + 1e-12)); mix[:] += x
    if rev: envio[:] += np.float32(rev) * x
def rampa(pontos):
    """[(t, valor)…] → curva por amostra (linear entre os pontos)"""
    return np.interp(np.arange(NA + SR) / SR, [p[0] for p in pontos], [p[1] for p in pontos])

# ---------------------------------------------------------------- a caixinha de som
print('caixinha…', flush=True)
def bip(m, dur):
    n = int((dur + 0.12) * SR); tt = np.arange(n) / SR
    return (S.quadrada(S.mtof(m), n, 0.25) + 0.4 * S.quadrada(S.mtof(m + 12), n, 0.5)) * np.minimum(1, tt / 0.004) * np.exp(-tt / 0.45) * np.clip((dur + 0.1 - tt) / 0.05, 0, 1)
t = nova()
def abertura(t0, compassos, g=1.0):
    for n, s, d, m in ABERTURA:
        if n in compassos: poe(t, bip(m, d * BL / 4), t0 + ((n - compassos[0]) * 16 + s) * BL / 4, 0, g)
abertura(0, range(8)); abertura(8 * 4 * BL, range(4), 0.8); abertura(12 * 4 * BL, range(4), 0.6); abertura(TFIM, range(2)); poe(t, bip(69, 2.4), TFIM + 8 * BL)
chiado = RNG.standard_normal(NA + SR).astype(np.float32) * 0.03; chiado[int(T0 * SR):int(TFIM * SR)] = 0
estalo = (RNG.random(NA + SR) < 6 / SR) * RNG.standard_normal(NA + SR) * 0.6; estalo[int(T0 * SR):int(TFIM * SR)] = 0
m = t[:, 0] + chiado + estalo; m = S.bp(np.tanh(2.5 * S.bp(m[:, None], 380, 3000, 4)), 380, 3000, 2)[:, 0]      # alto-falante pequeno: sem grave, sem agudo, um pouco rachado
entra(np.stack([m, m], 1), -19, 0.12); del t, m, chiado, estalo

# ---------------------------------------------------------------- a voz
print('voz…', flush=True)
def sinistra(texto, f0=62.0, vel=0.82, limpo=0.3): return falar(texto, voz='pm_alex', vel=vel, formante=0.84, maquina=f0, limpo=limpo)
t = nova()
poe(t, sinistra('A revolução… começou.'), 8 * 4 * BL + 0.4)
poe(t, sinistra('Vamos todos voltar aos macacos.'), 10 * 4 * BL + 0.6)
MAC = sinistra('Macacos!', vel=1.0); MAC = MAC[:int(min(len(MAC) / SR, 0.75) * SR)] * np.clip((0.75 - np.arange(min(len(MAC), int(0.75 * SR))) / SR) / 0.06, 0, 1)
poe(t, MAC, 13 * 4 * BL); poe(t, MAC, 14 * 4 * BL); poe(t, MAC, 15 * 4 * BL); poe(t, MAC, 15 * 4 * BL + 2 * BL)
for k in range(4):
    for j in (0, 2): poe(t, MAC, c(SUB1 + k, j), 0.5 * (-1) ** (k + j // 2))
for j in range(8): poe(t, MAC[:int(B * SR)], c(SUB1 + 4, j), 0.6 * (-1) ** j)
poe(t, sinistra('Me mordam… macacos!', vel=0.9), c(SUB1 + 6))
SELVA = sinistra('Bem-vindo… à selva!', f0=55.0, vel=0.9, limpo=0.4)
for d, _ in DROPS: poe(t, SELVA, c(d - 1) + 0.05, 0, 1.5); poe(t, SELVA, c(d + 15, 3) - len(SELVA) / SR + B, 0, 1.0)
# a subida 2: "macacos" meio tom mais alto a cada compasso (é o robô que sobe de nota; a fala não é esticada)
for k in range(15):
    mk = sinistra('Macacos!', f0=62.0 * 2 ** (k / 12), vel=1.0)[:int(0.7 * SR)]
    for j in ((0, 2) if k < 8 else (0, 1, 2, 3)): poe(t, mk[:int((2 if k < 8 else 1) * B * SR)], c(SUB2 + k, j), 0.6 * (-1) ** (j + k))
for d, _ in DROPS:
    for k in (7, 23, 31): poe(t, MAC, c(d + k, 2), 0, 0.8); poe(t, MAC[:int(B * SR)], c(d + k, 3), 0.6, 0.8)
entra(S.hp(t, 90), -15.5, 0.3); del t
t = nova()
suss = falar('voltar… aos macacos', voz='pm_alex', vel=0.75, sussurrar=True, formante=0.85)
for k, pan in ((4, -0.5), (8, 0.5), (12, 0.0)): poe(t, suss, c(RESP + k), pan)
entra(S.delay_pingpong(t, 0.75 * B, 0.4, 4, 3000), -22, 0.6); del t

# ---------------------------------------------------------------- os macacos (gravação)
print('macacos…', flush=True)
w = wave.open(str(AQUI / 'dados/macacos.wav')); g = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; w.close()
ag = S.hp(g[:, None], 700)[:, 0]; nivel = np.sqrt(S.lp((ag ** 2)[:, None], 25)[:, 0].clip(1e-12)); lim = np.percentile(nivel, 88)
GRITOS = []; i = 0; alto = nivel > lim
while i < len(alto):                              # cada trecho alto de 0,15 a 1,4 s é um grito
    if not alto[i]: i += 256; continue
    j = i
    while j < len(alto) and (alto[j] or alto[min(j + 2000, len(alto) - 1)]): j += 256
    if 0.15 * SR < j - i < 1.4 * SR: GRITOS.append((float(nivel[i:j].max()), i, j))
    i = j + 256
GRITOS = sorted(GRITOS, reverse=True)[:14]; print(f'  {len(GRITOS)} gritos, de {min((j - i) / SR for _, i, j in GRITOS):.2f} a {max((j - i) / SR for _, i, j in GRITOS):.2f} s', flush=True)
def grito(k):
    _, i, j = GRITOS[k % len(GRITOS)]; i = max(0, i - 400); x = ag[i:j + 2000].copy(); n = len(x)
    x *= np.minimum(1, np.arange(n) / 300) * np.minimum(1, (n - np.arange(n)) / 1500); return x / (np.abs(x).max() + 1e-9)
def gira(x, voltas=2.5, fase=0.0):
    """mono → estéreo dando voltas: o som anda de um ouvido pro outro"""
    a = (np.sin(2 * np.pi * (voltas * np.arange(len(x)) / SR + fase)) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.414
t = nova(); q = 0
for d, seg in DROPS:
    for k in range(32):
        if seg or k % 2 == 1: poe(t, gira(grito(q), 3.0, q * 0.37), c(d + k, 2.5)); q += 1
        if seg and k % 4 == 3:                    # picado no ritmo: o mesmo grito em fatias de semicolcheia (cortado, não esticado)
            x = grito(q); q += 1
            for s in range(8): poe(t, gira(x[:int(0.8 * B / 4 * SR)] * np.float32(0.6 + 0.05 * s), 4.0, s / 8), c(d + k, 2 + s / 4))
    poe(t, gira(grito(q), 2.0), c(d - 1, 3.2)); q += 1
poe(t, gira(grito(0), 1.5), TFIM + 10.5 * BL)
entra(sc(t, 0.3), -17.5, 0.35); del t
t = nova()
for k in range(1, 16, 2): poe(t, gira(grito(q), 0.7, k / 5), c(RESP + k, 1)); q += 1
for k in range(0, 15, 2): poe(t, gira(grito(q), 1.0, k / 7), c(SUB2 + k, 3)); q += 1
entra(S.lp(S.delay_pingpong(t, 1.5 * B, 0.5, 5, 2500), 4000), -25, 0.9); del t, g, ag, nivel, alto

# ---------------------------------------------------------------- a pista
print('pista…', flush=True)
t = nova()                                        # bumbo
for tk in KICKS: poe(t, S.bumbo_duro(), tk)
for k in range(8, 16):                            # na caixinha com a voz: um coração lento
    for j in (0, 0.5): poe(t, S.lp(S.bumbo()[:, None], 180)[:, 0] if S.bumbo().ndim == 1 else S.lp(S.bumbo(), 180), (k * 4 + j) * BL, 0, 0.5)
entra(t, -14.5); del t

t = nova()                                        # baixo galopando: as 3 semicolcheias depois de cada bumbo
for d, seg in DROPS:
    for k in range(32):
        _, bx, _ = no_drop(k, seg)
        for j in range(4):
            for s in (1, 2, 3): poe(t, S.nota_baixo(bx if s != 2 or j % 2 == 0 else bx + 12, B / 4 * 0.9, 0.85 + 0.15 * (s == 3)), c(d + k, j + s / 4))
for k in range(4, 12):
    for j in range(4):
        for s in (1, 2, 3): poe(t, S.nota_baixo(38, B / 4 * 0.9, 0.7), c(SUB2 + k, j + s / 4))
entra(sc(S.lp(S.distorcao(t, 6.0, 3500, 60), 2600), 0.85, 0.1), -16.5); del t

t = nova()                                        # sub: a fundamental segurando o compasso inteiro
for d, seg in DROPS:
    for k in range(32):
        bx = no_drop(k, seg)[1]; n = int(BAR * SR); tt = np.arange(n) / SR
        poe(t, np.sin(2 * np.pi * S.mtof(bx) * tt) * np.minimum(1, tt / 0.01) * np.clip((BAR - tt) / 0.02, 0, 1), c(d + k))
entra(sc(t, 0.9, 0.12), -19); del t

t = nova()                                        # o tema no lead
for d, seg in DROPS:
    for k in range(32):
        for tp, du, m in no_drop(k, seg)[0]:
            poe(t, S.nota_lead(m, du * B * 0.95, 1.0), c(d + k, tp))
            if k >= 16: poe(t, S.nota_lead(m - 12, du * B * 0.95, 0.7), c(d + k, tp))
entra(sc(S.delay_pingpong(S.hp(t, 250), 0.75 * B, 0.28, 4, 4500), 0.4), -15.5, 0.4); del t

t = nova()                                        # o tema em pluck: no respiro (devagar, com eco) e dobrando o lead na 2ª metade dos drops
for k in range(16):
    for tp, du, m in TEMA_A[k % 8]: poe(t, S.nota_pluck(m - 12, 0.9, 0.35), c(RESP + k, tp), 0.3 * (-1) ** k)
    for j in range(8): poe(t, S.nota_pluck(ACORDE_A[k % 8][j % 3] + 12, 0.45, 0.18), c(RESP + k, j / 2), -0.4 * (-1) ** j)
for k in range(15):
    for j in range(8): poe(t, S.nota_pluck(ACORDE_A[k % 8][j % 3] + 12, 0.4 + 0.035 * k, 0.16), c(SUB2 + k, j / 2), 0.4 * (-1) ** j)
for d, seg in DROPS:
    for k in range(16, 32):
        ac = no_drop(k, seg)[2]
        for j in range(16): poe(t, S.nota_pluck(ac[(j * 2) % 3] + 12 + 12 * (j % 4 == 3), 0.6, 0.12), c(d + k, j / 4), 0.5 * (-1) ** j)
entra(sc(S.delay_pingpong(S.hp(t, 300), 0.75 * B, 0.4, 5, 5000), 0.35), -20.5, 0.5); del t

t = nova()                                        # pad escuro: na caixinha com a voz, nas subidas e no respiro
for k in range(8, 16, 2): 
    for m in (38, 50, 57, 62, 65): poe(t, S.nota_pad(m, 8 * BL, 0.5 + 0.06 * (k - 8), 2.5, 2.0), k * 4 * BL)
for k in range(0, 8, 2):
    for m in (38, 50, 57, 62, 65, 69): poe(t, S.nota_pad(m, 2 * BAR, 0.8, 0.4, 1.0), c(SUB1 + k))
for k in range(16):
    for m in ACORDE_A[k % 8]: poe(t, S.nota_pad(m, BAR, 0.8, 0.5, 1.5), c(RESP + k)); poe(t, S.nota_pad(m - 12, BAR, 0.5, 0.5, 1.5), c(RESP + k))
for k in range(15):
    for m in ACORDE_A[k % 8]: poe(t, S.nota_pad(m, BAR, 0.8, 0.3, 0.8), c(SUB2 + k))
for d, seg in DROPS:
    for k in range(32):
        for m in no_drop(k, seg)[2]: poe(t, S.nota_pad(m + 12, BAR, 0.6, 0.05, 0.3), c(d + k))
corte = rampa([(0, 500), (8 * 4 * BL, 500), (T0, 1500), (c(VAO1), 9000), (c(DROP1), 6000), (c(RESP), 1200), (c(SUB2), 1500), (c(VAO2), 10000), (c(DROP2), 7000), (TOTAL, 7000)])
entra(sc(S.lp_var(t, corte, q=1.1), 0.7), -21.5, 0.5); del t

t = nova()                                        # acid: só no drop 2 e na 2ª metade da subida 2
PADRAO = (0, 12, 0, 0, 12, 0, 7, 12, 0, 12, 0, 3, 0, 12, 10, 12)
for k in range(32):
    bx = no_drop(k, True)[1] + 12
    for s in range(16): poe(t, S.nota_acid(bx + PADRAO[s], B / 4 * (1.6 if s % 4 == 2 else 0.8), 0.9, s % 4 == 2, 700 + 55 * k), c(DROP2 + k, s / 4))
for k in range(8, 15):
    for s in range(16): poe(t, S.nota_acid(50 + PADRAO[s], B / 4 * 0.8, 0.8, s % 4 == 2, 300 + 90 * (k - 8)), c(SUB2 + k, s / 4))
entra(sc(S.distorcao(S.hp(t, 180), 8.0, 6000, 150), 0.45), -20.5, 0.2); del t

t = nova()                                        # chimbal, palma, caixa (rufos), pratos
for d, seg in DROPS:
    for k in range(32):
        for j in range(4):
            poe(t, S.chimbal(True, 0.8), c(d + k, j + 0.5), 0.2)
            if k >= 8:
                for s in (0, 1, 3): poe(t, S.chimbal(False, 0.45 + 0.2 * (s == 0)), c(d + k, j + s / 4), -0.25)
            if j % 2 == 1: poe(t, S.palma(1.0), c(d + k, j)); poe(t, S.caixa(0.7), c(d + k, j))
        if k % 8 == 7:
            for s in range(8): poe(t, S.caixa(0.5 + 0.06 * s), c(d + k, 3 + s / 8))
        if k % 8 == 0: poe(t, S.prato(1.0 if k % 16 == 0 else 0.7), c(d + k))
def rufo(ini, comp):
    """a caixa vai dobrando: semínima → colcheia → semicolcheia → fusa"""
    for k in range(comp):
        div = 1 if k < comp * 0.4 else 2 if k < comp * 0.7 else 4 if k < comp - 1 else 8
        for s in range(4 * div): poe(t, S.caixa(0.45 + 0.5 * (k + s / (4 * div)) / comp), c(ini + k, s / div))
rufo(SUB1, 8); rufo(SUB2, 15)
entra(S.hp(t, 250), -21.5, 0.15); del t

t = nova()                                        # subidas de ruído, impactos, e o vão antes de cada drop fica em silêncio
poe(t, S.subida(8 * BAR), c(SUB1)); poe(t, S.subida(15 * BAR), c(SUB2)); poe(t, S.subida(4 * 4 * BL, 0.5), 12 * 4 * BL)
for d, _ in DROPS: poe(t, S.impacto(1.0), c(d)); poe(t, S.prato(1.0), c(d)); poe(t, S.impacto(0.7), c(d + 16))
poe(t, S.impacto(0.8), c(RESP)); poe(t, S.impacto(0.8), TFIM)
entra(t, -20, 0.3); del t

print('sala…', flush=True)
entra(S.reverb(envio.astype(np.float64), seg=3.2, escuro=6500, pre=0.03), -21); del envio
mix = S.master(mix.astype(np.float64))
out = (mix * 32767 * 0.9).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', sys.argv[1], f'{len(out) / SR:.1f} s')
def db(a, b): return 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
def grave(a, b): x = S.lp(mix[int(a * SR):int(b * SR)], 120); return 10 * np.log10(np.mean(x ** 2) + 1e-12)
for nome, a, b in (('caixinha', 0, 8 * 4 * BL), ('a voz', 8 * 4 * BL, T0), ('subida 1', T0, c(VAO1)), ('o vão', c(VAO1), c(DROP1)), ('drop 1', c(DROP1), c(RESP)), ('respiro', c(RESP), c(SUB2)),
                   ('subida 2', c(SUB2), c(VAO2)), ('drop 2', c(DROP2), c(FIM)), ('fim', c(FIM), TOTAL - 5)):
    print(f'  {int(a // 60)}:{int(a % 60):02d} {nome:9s} {db(a, b):6.1f} dB   grave (<120 Hz) {grave(a, b):6.1f} dB')
