"""Pista eletrônica em cima de uma gravação, sem esticar nada: o motor comum das faixas do Clube da Esquina.
A faixa inteira segue a gravação 1:1 pela grade de batidas (dados/batidas.json) e pela harmonia por compasso
(dados/harmonia.json), as duas feitas por motor/preparar_gravacao.py. Cada faixa é um roteiro curto: uma lista de
seções (em batidas R da gravação), cada uma com um KIT (o estilo: house, trip-hop, breakbeat, trance…), um nível v
(0 = só a banda, 1 = leve, 2 = groove, 3 = cheio) e marcas (sobe, sil, eco, banda). O motor cuida do resto: eventos,
volume por seção, a voz (stem do demucs, realçada, com sala), a banda (stems, com baixo e bateria tirados quando o kit
os substitui), mix, master e a tabela de energia.
    P = Pista(pasta, compasso=4, intro=16); P.secoes = [dict(nome=…, a=…, b=…, kit='house', v=2), …]; P.fazer(saida)"""
import json, pathlib, sys, wave
from collections import defaultdict
import numpy as np, soundfile as sf
import sinte as S
SR = S.SR; F32 = np.float32; RNG = np.random.default_rng(1972)
_MTOF = S.mtof
def em(pc, lo): return lo + (pc - lo) % 12

# ---------------------------------------------------------------- instrumentos de fora do sinte
def rhodes(m, dur, vel=1.0):
    """piano elétrico: FM de 2 operadores com o índice caindo + um parcial alto que some rápido"""
    f = float(S.mtof(m)); n = int((dur + 0.6) * SR); t = np.arange(n) / SR
    idx = (0.4 + 1.6 * vel) * np.exp(-t / 0.35) + 0.25
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) + 0.25 * vel * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t / 0.05)
    env = np.minimum(1, t / 0.004) * np.exp(-t / (1.8 * (261 / f) ** 0.4)) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.15))
    return np.tanh(0.9 * s * env) * vel
def sub(m, dur, vel=1.0):
    f = float(S.mtof(m)); n = int((dur + 0.12) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    return np.tanh(1.4 * s * np.minimum(1, t / 0.02) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.04))) * vel
def reese(m, dur, vel=1.0):
    """baixo 'reese' (drum and bass, breakbeat): duas serras desafinadas com filtro baixo"""
    f = float(S.mtof(m)); n = int((dur + 0.08) * SR); t = np.arange(n) / SR
    s = S.serra(f * 0.994, n) + S.serra(f * 1.006, n) + 0.8 * np.sin(2 * np.pi * f / 2 * t)
    return np.tanh(1.2 * S.lp(s, 420) * np.minimum(1, t / 0.008) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.03))) * vel
def caixa_seca(vel=1.0):
    n = int(0.28 * SR); t = np.arange(n) / SR
    corpo = np.sin(2 * np.pi * (185 * t + 1.2 * (1 - np.exp(-t / 0.02)))) * np.exp(-t / 0.07)
    return np.tanh(1.5 * (0.7 * corpo + 0.9 * S.bp(RNG.standard_normal(n), 900, 5500) * np.exp(-t / 0.085))) * vel
def caixa_gate(vel=1.0):
    """caixa de synthwave: estouro largo que corta de repente (gated reverb)"""
    n = int(0.36 * SR); t = np.arange(n) / SR
    s = 0.6 * np.sin(2 * np.pi * 200 * t) * np.exp(-t / 0.05) + S.bp(RNG.standard_normal(n), 500, 7000) * np.where(t < 0.26, 1.0, np.exp(-(t - 0.26) / 0.012)) * 0.9
    return np.tanh(1.3 * s) * vel
def aro(vel=1.0):
    n = int(0.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1700 * t) + 0.5 * np.sin(2 * np.pi * 2650 * t)) * np.exp(-t / 0.012) * vel
def conga(m, vel=1.0):
    f = float(_MTOF(m)); n = int(0.25 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * (t + 0.004 * np.exp(-t / 0.01))) * np.exp(-t / 0.09) + 0.3 * S.bp(RNG.standard_normal(n), 1500, 5000) * np.exp(-t / 0.008)
    return s * vel
def shaker(vel=1.0):
    n = int(0.07 * SR); t = np.arange(n) / SR
    return S.hp(RNG.standard_normal(n), 5500) * np.minimum(1, t / 0.012) * np.exp(-t / 0.03) * vel
def ride(vel=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t + RNG.random() * 6) for f in (3150, 4370, 5210, 6830)) * 0.15
    return (s * np.exp(-t / 0.35) + S.hp(RNG.standard_normal(n), 6000) * np.exp(-t / 0.12) * 0.5) * vel
def vinil(seg):
    n = int(seg * SR); x = np.zeros((n, 2), dtype=F32)
    for c in range(2):
        x[:, c] = S.bp(RNG.standard_normal(n), 1500, 7000) * 0.05
        for i in RNG.integers(0, n - 200, int(seg * 7)):
            k = int(RNG.integers(8, 60)); x[i:i + k, c] += (RNG.standard_normal(k) * np.exp(-np.arange(k) / (k / 4)) * RNG.uniform(0.2, 1.0)).astype(F32)
    return x

# ---------------------------------------------------------------- kits: o que cada estilo toca numa batida
# cada kit recebe (P, c): c.r batida, c.i batida dentro da seção, c.fr 0→1 na seção, c.t / c.dt segundos, c.j tempo do
# compasso, c.n tempos por compasso, c.baixo / c.cls harmonia, c.v nível (1 leve, 2 groove, 3 cheio), c.prox (dur. do acorde)
def _acorde(P, c, faixa, fn, lo, dur, vel, *extra, n=3, abre=0.0):
    for q, m in enumerate(sorted(em(p, lo) for p in c.cls[:n])): P.ev(faixa, c.t + abre * q, fn, m, dur, vel, *extra, pan=(q - (n - 1) / 2) * 0.4)
def _pad(P, c, lo=57, vel=0.7, at=0.4):
    if c.j == 0:
        P.ev('pad', c.t, S.nota_pad, em(c.baixo, lo - 12), c.prox, 0.6, at, 1.3)
        for m in sorted(em(p, lo) for p in c.cls[:3]): P.ev('pad', c.t, S.nota_pad, m, c.prox, vel, at, 1.4)
def _chim16(P, c, v=0.35, pan=0.25):
    for q in range(4): P.ev('chimbal', c.t + q * c.dt / 4, S.chimbal, False, v + (0.3 if q == 2 else 0), pan=pan)
def _contra(c): return c.j % 2 == 1 if c.n % 2 == 0 else c.j == c.n - 1          # o tempo da palma/caixa
def _rola(P, c, lo=33, vel=0.9):
    for q in (1, 2, 3): P.ev('baixo', c.t + q * c.dt / 4, S.nota_baixo, em(c.baixo, lo), c.dt / 4 * 0.8, vel)

def kit_house(P, c, tribal=False, deep=True):
    """house: bumbo em todo tempo, chimbal aberto no contratempo, palma no 2 e no 4, baixo no contratempo, golpes de piano elétrico"""
    if c.v == 1:
        P.kick(c.t, 0.5 + 0.3 * c.fr, 'bumbof'); P.ev('chimbal', c.t + c.dt / 2, S.chimbal, False, 0.25, pan=0.3); _pad(P, c); return
    P.kick(c.t, 0.85 if c.v == 2 else 1.0)
    P.ev('aberto', c.t + c.dt / 2, S.chimbal, True, 0.4 if c.v == 2 else 0.55, pan=-0.15)
    if _contra(c): P.ev('palma', c.t, S.palma, 0.75 if c.v == 2 else 1.0)
    if c.v == 3: _chim16(P, c)
    else: P.ev('shaker', c.t + c.dt / 4, shaker, 0.35, pan=0.3); P.ev('shaker', c.t + 3 * c.dt / 4, shaker, 0.5, pan=0.3)
    # baixo: a nota no contratempo (o "e"), com a 8ª no fim do compasso
    P.ev('baixo', c.t + c.dt / 2, S.nota_baixo, em(c.baixo, 33), c.dt * 0.42, 0.95)
    if c.j == c.n - 1: P.ev('baixo', c.t + 3 * c.dt / 4, S.nota_baixo, em(c.baixo, 33) + 12, c.dt * 0.2, 0.7)
    elif c.v == 3: P.ev('baixo', c.t + c.dt / 4, S.nota_baixo, em(c.baixo, 33), c.dt * 0.2, 0.55)
    # golpes de acorde: no "e" do 1 e antecipando o 3
    if c.j % 2 == 0:
        for d in ((0.5, 0.75) if c.j == 0 else (0.25,) if deep else (0.5,)):
            for q, m in enumerate(sorted(em(p, 57) for p in c.cls[:4])): P.ev('rhodes', c.t + d * c.dt, rhodes, m, c.dt * 0.4, 0.5, pan=(q - 1.5) * 0.3)
    if c.v == 3: _pad(P, c, 60, 0.6, 0.2)
    if tribal:
        for q, m, v in ((0.25, 60, 0.5), (0.75, 55, 0.7)) if c.j % 2 == 0 else ((0.5, 57, 0.6), (0.75, 60, 0.45), (0, 52, 0.5)):
            P.ev('conga', c.t + q * c.dt, conga, m, v, pan=-0.4 if m < 58 else 0.4)
def kit_tribal(P, c): kit_house(P, c, tribal=True, deep=False)

def kit_trance(P, c):
    """trance: bumbo, baixo rolante (3 semicolcheias entre os bumbos), arpejo, pads com gate, coro"""
    if c.v == 1:
        P.kick(c.t, 0.4 + 0.4 * c.fr, 'bumbof'); _pad(P, c)
    else:
        P.kick(c.t, 0.85 if c.v == 2 else 1.0, 'bumbo' if c.v == 2 else 'bumbod')
        P.ev('aberto', c.t + c.dt / 2, S.chimbal, True, 0.42 if c.v == 2 else 0.6, pan=-0.15)
        if _contra(c): P.ev('palma', c.t, S.palma, 0.75 if c.v == 2 else 1.0)
        _rola(P, c)
        if c.v == 3:
            _chim16(P, c); P.ev('ride', c.t, ride, 0.5, pan=0.35)
            if c.j == 0:
                for m in sorted(em(p, 57) for p in c.cls[:3]): P.ev('gate', c.t, S.nota_pad, m, c.prox * 0.99, 0.85, 0.01, 0.15)
                P.gate_jan.append((c.t, c.t + c.prox))
                for q, m in enumerate(sorted(em(p, 64) for p in c.cls[:3])): P.ev('coro', c.t, S.nota_coro, m, c.prox * 0.95, 0.45, pan=(q - 1) * 0.5)
        else: _pad(P, c)
    seq = sorted(em(p, 62) for p in c.cls[:3]); seq = seq + [seq[0] + 12]
    for q in range(4): P.ev('arp', c.t + q * c.dt / 4, S.nota_pluck, seq[(c.j * 4 + q) % 4], 0.5, 0.12, pan=0.35 * (1 if q % 2 else -1))

def kit_psy(P, c):
    """psytrance: bumbo seco, baixo em KBBB (3 semicolcheias), linha ácida, chimbal no contratempo"""
    if c.v == 1: P.kick(c.t, 0.5 + 0.3 * c.fr, 'bumbof'); _pad(P, c); return
    P.kick(c.t, 1.0, 'bumbod'); _rola(P, c, 33, 1.0)
    P.ev('chimbal', c.t + c.dt / 2, S.chimbal, False, 0.6, pan=0.2)
    if c.v == 3:
        _chim16(P, c, 0.25); P.ev('aberto', c.t + c.dt / 2, S.chimbal, True, 0.4, pan=-0.15)
        if _contra(c): P.ev('palma', c.t, S.palma, 0.8)
    ter = (c.cls[1] - c.baixo) % 12 if c.cls[0] == c.baixo else 7      # a terça do acorde (maior ou menor), não sempre menor
    pad = [0, 12, 0, 7, 0, 12, ter, 0, 0, 12, 7, 0, 12, 0, ter, 7]
    for q in range(4):
        nn = pad[(c.j * 4 + q) % 16]
        P.ev('acid', c.t + q * c.dt / 4, S.nota_acid, em(c.baixo, 45) + nn, c.dt / 4 * 0.85, 0.8, nn == 12 or q == 0, 600 + 2200 * (0.4 + 0.6 * c.fr) * (c.v - 1) / 2)

def kit_acid(P, c):
    """acid house: bumbo, palma, chimbal aberto e a 303 andando"""
    if c.v == 1: P.kick(c.t, 0.5 + 0.3 * c.fr, 'bumbof'); _pad(P, c); return
    P.kick(c.t, 0.9 if c.v == 2 else 1.0); P.ev('aberto', c.t + c.dt / 2, S.chimbal, True, 0.5, pan=-0.15)
    if _contra(c): P.ev('palma', c.t, S.palma, 0.85)
    if c.v == 3: _chim16(P, c, 0.3)
    ter = (c.cls[1] - c.baixo) % 12 if c.cls[0] == c.baixo else 7
    pad = [0, 0, 12, 0, 7, 0, 0, 12, 0, ter, 0, 12, 0, 7, 12, 0]
    for q in range(4):
        nn = pad[(c.j * 4 + q) % 16]
        P.ev('acid', c.t + q * c.dt / 4, S.nota_acid, em(c.baixo, 36) + nn, c.dt / 4 * (0.9 if nn else 0.6), 0.85, nn in (12, 7), 500 + 2600 * c.fr * (c.v - 1) / 2 + 300)
    if c.j == 0: P.ev('sub', c.t, sub, em(c.baixo, 28), c.prox * 0.97, 0.7)
    _pad(P, c, 57, 0.5)

def kit_techno(P, c):
    """techno melódico escuro: bumbo fundo, rumble, chimbal no contratempo, arpejo lento com filtro, pad"""
    if c.v == 1: P.kick(c.t, 0.5 + 0.3 * c.fr, 'bumbof'); _pad(P, c, 55); return
    P.kick(c.t, 1.0, 'bumbod')
    for q in (1, 2, 3): P.ev('sub', c.t + q * c.dt / 4, sub, em(c.baixo, 28), c.dt / 4 * 0.7, 0.5 + 0.1 * q)
    P.ev('chimbal', c.t + c.dt / 2, S.chimbal, False, 0.6, pan=0.2)
    if c.v == 3:
        P.ev('aberto', c.t + c.dt / 2, S.chimbal, True, 0.4, pan=-0.2); _chim16(P, c, 0.2)
        if _contra(c): P.ev('palma', c.t, S.palma, 0.7)
    seq = sorted(em(p, 60) for p in c.cls[:3])
    for q in (0, 1.5, 3):
        if q < 4: P.ev('arp', c.t + q * c.dt / 4, S.nota_pluck, seq[int(c.j + q) % 3], 0.6, 0.25, pan=0.3 * (1 if q else -1))
    _pad(P, c, 55, 0.7, 0.6)

def kit_triphop(P, c, pesado=False):
    """trip-hop: batida quebrada lenta com suingue, caixa seca, sub em nota longa, piano elétrico"""
    if c.v == 1: _pad(P, c, 60, 0.6, 0.5); return
    ciclo = (c.i % 4) if c.n != 3 else c.j; sw = 0.045
    pat = dict(b={0: 1.0, 7: 0.5, 10: 0.85}, cx={4: 0.85, 12: 0.9}, f={15: 0.3, 9: 0.2}) if c.v == 2 else \
        dict(b={0: 1.0, 3: 0.6, 10: 0.95, 11: 0.55}, cx={4: 1.0, 12: 1.0}, f={7: 0.3, 15: 0.4, 14: 0.25})
    for s_ in range(4 * ciclo, 4 * ciclo + 4):
        tt = c.t + ((s_ % 4) / 4 + (sw if s_ % 2 else 0)) * c.dt
        if s_ in pat['b']: P.kick(tt, pat['b'][s_])
        if s_ in pat['cx']: P.ev('caixa_seca', tt, caixa_seca, pat['cx'][s_]); P.ev('palma', tt + 0.008, S.palma, 0.6 * pat['cx'][s_])
        if s_ in pat['f']: P.ev('caixa_seca', tt, caixa_seca, pat['f'][s_] * 0.6)
        if s_ % 2 == 0: P.ev('chimbal', tt, S.chimbal, False, 0.5 if s_ % 4 == 2 else 0.3, pan=0.25)
        elif c.v == 3: P.ev('chimbal', tt, S.chimbal, False, 0.2, pan=0.25)
    if c.j == 0:
        P.ev('sub', c.t, sub, em(c.baixo, 24 if c.baixo >= 5 else 36), c.prox * 0.97, 0.9)
        _acorde(P, c, 'rhodes', rhodes, 55, c.prox * 0.95, 0.55, n=4, abre=0.012)
        if c.v == 3: _acorde(P, c, 'cordas', S.nota_arco, 62, c.prox * 0.99, 0.7)

def kit_down(P, c):
    """downtempo épico: meio-tempo (bumbo no 1, caixa larga no 3), sub, pad grande, cordas no cheio"""
    if c.v == 1: _pad(P, c, 60, 0.7, 0.8); return
    meio = c.n // 2
    if c.j == 0: P.kick(c.t, 1.0, 'bumbod' if c.v == 3 else 'bumbo'); P.ev('sub', c.t, sub, em(c.baixo, 28), c.prox * 0.97, 0.9)
    if c.j == meio: P.ev('caixa_gate', c.t, caixa_gate, 0.9 if c.v == 3 else 0.7); P.ev('palma', c.t, S.palma, 0.6)
    if c.j == c.n - 1 and c.v == 3: P.kick(c.t + c.dt / 2, 0.7, 'bumbo')
    P.ev('chimbal', c.t, S.chimbal, False, 0.35, pan=0.25); P.ev('chimbal', c.t + c.dt / 2, S.chimbal, False, 0.25, pan=0.25)
    if c.v == 3:
        P.ev('shaker', c.t + c.dt / 4, shaker, 0.3, pan=-0.3); P.ev('shaker', c.t + 3 * c.dt / 4, shaker, 0.4, pan=-0.3)
        if c.j == 0: _acorde(P, c, 'cordas', S.nota_arco, 62, c.prox * 0.99, 0.75); P.ev('cordas', c.t, S.nota_arco, em(c.baixo, 43), c.prox * 0.99, 0.6)
    _pad(P, c, 57, 0.75, 0.6)
    seq = sorted(em(p, 67) for p in c.cls[:3])
    P.ev('arp', c.t + c.dt / 2, S.nota_pluck, seq[c.j % 3], 0.45, 0.3, pan=0.3 if c.j % 2 else -0.3)

def kit_synthwave(P, c):
    """synthwave: bumbo no 1 e 3, caixa com gate no 2 e 4, baixo em colcheias, pad brilhante, arpejo"""
    if c.v == 1: _pad(P, c, 60, 0.7, 0.3); P.ev('baixo', c.t, S.nota_baixo, em(c.baixo, 36), c.dt * 0.45, 0.6); return
    if _contra(c): P.ev('caixa_gate', c.t, caixa_gate, 0.9 if c.v == 3 else 0.75)
    else: P.kick(c.t, 1.0)
    if c.v == 3 and c.j == c.n - 1: P.kick(c.t + c.dt / 2, 0.7)
    for q in (0, 0.5): P.ev('baixo', c.t + q * c.dt, S.nota_baixo, em(c.baixo, 36) + (12 if (q and c.j % 2) else 0), c.dt * 0.42, 0.95)
    P.ev('chimbal', c.t, S.chimbal, False, 0.4, pan=0.25); P.ev('chimbal', c.t + c.dt / 2, S.chimbal, False, 0.3, pan=0.25)
    if c.v == 3: _chim16(P, c, 0.2)
    _pad(P, c, 60, 0.8, 0.08)
    seq = sorted(em(p, 67) for p in c.cls[:3]); seq = seq + [seq[1]]
    for q in range(2 if c.v == 2 else 4):
        P.ev('arp', c.t + q * c.dt / (2 if c.v == 2 else 4), S.nota_pluck, seq[(c.j * 2 + q) % 4], 0.5, 0.18, pan=0.35 * (1 if q % 2 else -1))

def kit_break(P, c, dnb=False):
    """breakbeat (ou drum and bass, com dnb=True: dois compassos de bateria por compasso da gravação): bumbo e caixa
    quebrados, fantasmas, baixo reese"""
    if c.v == 1: _pad(P, c, 57, 0.7, 0.5); P.kick(c.t, 0.4 + 0.3 * c.fr, 'bumbof'); return
    pas = 8 if dnb else 4                                            # divisões por batida da gravação
    ciclo = c.i % (2 if dnb else 4)                                  # o padrão cobre 16 passos
    b = {0: 1.0, 10: 0.9} if c.v == 2 else {0: 1.0, 10: 0.95, 3: 0.5, 13: 0.5}
    cx = {4: 1.0, 12: 1.0}; f = {7: 0.3, 9: 0.25, 15: 0.35} if c.v == 3 else {15: 0.3}
    if not dnb: ciclo = c.j % 4 if c.n == 4 else c.j
    if c.n == 5 and not dnb:                                         # 5/4 como 3 + 2: caixa no 2½ e no 5
        b = {0: 1.0, 10: 0.9} if c.v == 2 else {0: 1.0, 3: 0.5, 10: 0.95, 13: 0.6}
        cx = {6: 1.0, 16: 1.0}; f = {9: 0.25, 15: 0.3, 19: 0.35} if c.v == 3 else {19: 0.3}
    if c.n == 3 and not dnb: b = {0: 1.0, 5: 0.6}; cx = {8: 1.0}; f = {11: 0.3}
    for s_ in range(pas * ciclo, pas * ciclo + pas):
        tt = c.t + (s_ % pas) / pas * c.dt
        if s_ in b: P.kick(tt, b[s_], 'bumbod' if c.v == 3 else 'bumbo')
        if s_ in cx: P.ev('caixa', tt, S.caixa, cx[s_]); P.ev('caixa_seca', tt, caixa_seca, 0.8 * cx[s_])
        if s_ in f: P.ev('caixa_seca', tt, caixa_seca, f[s_] * 0.6)
        if s_ % 2 == 0: P.ev('chimbal', tt, S.chimbal, False, 0.5 if s_ % 4 == 0 else 0.3, pan=0.25)
        elif c.v == 3: P.ev('shaker', tt, shaker, 0.3, pan=-0.3)
    if c.j == 0 or c.i == 0:
        P.ev('reese', c.t, reese, em(c.baixo, 31), c.prox * 0.6, 0.95)
        P.ev('reese', c.t + c.prox * 0.75, reese, em(c.baixo, 31) + (12 if c.v == 3 else 0), c.prox * 0.22, 0.8)
    _pad(P, c, 60, 0.65, 0.2)
    if c.v == 3:
        seq = sorted(em(p, 67) for p in c.cls[:3])
        for q in (0, 0.75, 1.5):
            if q < 1: P.ev('arp', c.t + q * c.dt, S.nota_pluck, seq[(c.j + int(q * 4)) % 3], 0.5, 0.2, pan=0.3)
def kit_dnb(P, c): kit_break(P, c, dnb=True)

def kit_ambiente(P, c):
    """ambiente: pad largo, sub, um pluck raro; no cheio, cordas e bumbo de coração"""
    _pad(P, c, 60, 0.8, 1.0)
    if c.j == 0:
        P.ev('sub', c.t, sub, em(c.baixo, 28), c.prox * 0.97, 0.7)
        if c.v >= 2: _acorde(P, c, 'cordas', S.nota_arco, 62, c.prox * 0.99, 0.7); P.kick(c.t, 0.7, 'bumbof')
    if c.v >= 2 and c.j % 2 == 0:
        seq = sorted(em(p, 72) for p in c.cls[:3]); P.ev('arp', c.t + c.dt / 2, S.nota_pluck, seq[(c.j // 2) % 3], 0.4, 0.4, pan=0.3 if c.j else -0.3)
    if c.v == 3:
        P.kick(c.t, 0.9, 'bumbo')
        if _contra(c): P.ev('palma', c.t, S.palma, 0.6)
        P.ev('aberto', c.t + c.dt / 2, S.chimbal, True, 0.35, pan=-0.15); _rola(P, c, 33, 0.7)

def kit_ritmo(P, c):
    """só o chão do house, sem nota nenhuma (pra gravação de harmonia difícil: baixo e acordes ficam com a banda)"""
    if c.v == 1: P.kick(c.t, 0.5 + 0.3 * c.fr, 'bumbof'); P.ev('chimbal', c.t + c.dt / 2, S.chimbal, False, 0.25, pan=0.3); return
    P.kick(c.t, 0.85 if c.v == 2 else 1.0)
    P.ev('aberto', c.t + c.dt / 2, S.chimbal, True, 0.4 if c.v == 2 else 0.55, pan=-0.15)
    if c.r % 2 == 1: P.ev('palma', c.t, S.palma, 0.75 if c.v == 2 else 1.0)
    P.ev('shaker', c.t + c.dt / 4, shaker, 0.35, pan=0.3); P.ev('shaker', c.t + 3 * c.dt / 4, shaker, 0.5, pan=0.3)
    if c.v == 3:
        _chim16(P, c, 0.3)
        for q, m, v in ((0.25, 60, 0.5), (0.75, 55, 0.7)) if c.r % 2 == 0 else ((0.5, 57, 0.6), (0.75, 60, 0.45)):
            P.ev('conga', c.t + q * c.dt, conga, m, v, pan=-0.4 if m < 58 else 0.4)

KITS = dict(house=kit_house, ritmo=kit_ritmo, tribal=kit_tribal, trance=kit_trance, psy=kit_psy, acid=kit_acid, techno=kit_techno, triphop=kit_triphop,
            down=kit_down, synthwave=kit_synthwave, breakbeat=kit_break, dnb=kit_dnb, ambiente=kit_ambiente)
SUBSTITUI = dict(ritmo=(), house=('drums', 'bass'), tribal=('bass',), trance=('drums', 'bass'), psy=('drums', 'bass'), acid=('drums', 'bass'),
                 techno=('drums', 'bass'), triphop=('drums', 'bass'), down=('drums',), synthwave=('drums', 'bass'),
                 breakbeat=('drums', 'bass'), dnb=('drums', 'bass'), ambiente=())
ROLO = ('ritmo', 'house', 'tribal', 'trance', 'psy', 'acid', 'techno', 'breakbeat', 'dnb', 'synthwave')    # estilos com rufo de caixa na subida
# (faixa de eventos) → (referência em dB, envio de reverb)
NIVEIS = dict(bumbod=(-14, 0), bumbo=(-15, 0), bumbof=(-18, 0), caixa=(-20, 0.2), caixa_seca=(-18, 0.3), caixa_gate=(-16.5, 0.35),
              palma=(-22, 0.2), chimbal=(-29.5, 0.05), aberto=(-27.5, 0.1), shaker=(-30, 0.1), ride=(-28, 0.1), pratos=(-25, 0.2),
              conga=(-23, 0.25), aro=(-27, 0.4), fx=(-24, 0.2), rufo=(-22, 0.2), baixo=(-17.5, 0), sub=(-17, 0), reese=(-16.5, 0), acid=(-21, 0.1),
              arp=(-22, 0.3), pad=(-22, 0.5), gate=(-20, 0.35), coro=(-23, 0.7), rhodes=(-21.5, 0.35), cordas=(-21, 0.6),
              lead=(-17, 0.35), tema=(-18.5, 0.5), extra=(-18, 0.4))

class _C: pass
class Pista:
    def __init__(self, pasta, compasso=4, intro=0, cauda=1.0, fase=None):
        self.dados = pathlib.Path(pasta) / 'dados'; self.n = compasso; self.intro = intro
        self.BAT = np.array(json.load(open(self.dados / 'batidas.json'))['lisa'])
        self.H = json.load(open(self.dados / 'harmonia.json')); self.afin = self.H['afinacao']
        self.fase = self.H.get('fase', 0) if fase is None else fase
        S.mtof = lambda m, a=self.afin: _MTOF(np.asarray(m, dtype=float) + a)        # os synths na afinação da fita
        self.per0 = float(self.BAT[8] - self.BAT[0]) / 8; self.T0 = intro * self.per0; self.OFF = self.T0 - float(self.BAT[0]) if intro else 0.0
        self.dur_grav = sf.info(str(self.dados / 'gravacao.wav')).duration; self.DUR = self.OFF + self.dur_grav + cauda
        self.EV = defaultdict(list); self.kicks = []; self.gate_jan = []; self.secoes = []; self.niveis = dict(NIVEIS)
        self.voz_db = -12.0; self.banda_db = -17.0; self.vinil_db = None; self.extra = None
        self.titulo = self.resumo = self.credito = ''
        self.tercina = False
    def tb(self, r):
        r = float(r); B = self.BAT
        if r < 0: return self.T0 + r * self.per0
        return self.OFF + (float(np.interp(r, np.arange(len(B)), B)) if r <= len(B) - 1 else float(B[-1] + (r - len(B) + 1) * (B[-1] - B[-2])))
    def harm(self, r):
        c = self.H['compassos']; k = min(max(0, (int(r) - self.fase) // self.n), len(c) - 1); return c[k]['baixo'], c[k]['classes']
    def ev(self, faixa, t0, fn, *args, pan=0.0, g=1.0): self.EV[faixa].append((t0, fn, args, pan, g))
    def kick(self, t, v=1.0, tipo='bumbo'):
        self.ev(tipo, t, S.bumbo_duro if tipo == 'bumbod' else S.bumbo, v); self.kicks.append(t)
    def sec(self, r): return next((s for s in self.secoes if s['a'] <= r < s['b']), None)
    def K(self, nome, ponta='a'): return next(s[ponta] for s in self.secoes if s['nome'] == nome)
    def rampa(self, chave, padrao):
        """automação por seção: s[chave] = valor ou (início, fim); padrao(s) quando a seção não diz"""
        TT = self._TT; p = []
        for s in self.secoes:
            v = s.get(chave, padrao(s)); v = v if isinstance(v, (tuple, list)) else (v, v)
            p += [(self.tb(s['a']) + 0.01, v[0]), (self.tb(s['b']) - 0.01, v[1])]
        p = [(0, p[0][1])] + p + [(self.DUR, p[-1][1])]; return np.interp(TT, *zip(*p)).astype(F32)
    # ------------------------------------------------------------ os eventos de todas as seções
    def _eventos(self):
        sils = []
        for s in self.secoes:
            if s.get('sil'): sils.append((self.tb(s['b'] - s['sil']), self.tb(s['b'])))
        self.sils = sils
        for s in self.secoes:
            kit = s.get('kit'); v = s.get('v', 0)
            for r in range(s['a'], s['b']):
                t = self.tb(r)
                if not kit or v == 0 or any(a - 1e-6 <= t < b - 1e-6 for a, b in sils): continue
                c = _C(); c.r = r; c.i = r - s['a']; c.fr = c.i / max(1, s['b'] - s['a'] - 1); c.t = t; c.dt = self.tb(r + 1) - t
                c.j = (r - self.fase) % self.n; c.n = self.n; c.baixo, c.cls = self.harm(r); c.v = v; c.s = s
                c.prox = self.tb(r - c.j + self.n) - t
                marca = {k: len(v) for k, v in self.EV.items()}; nk = len(self.kicks)
                if c.i == 0 and c.j != 0:                             # seção que começa no meio do compasso: o acorde entra já
                    j0 = c.j; c.j = 0; c.prox = self.tb(r - j0 + self.n) - t
                KITS[kit](self, c)
                if self.tercina:                                      # batida dividida em 3: o "e" vai pro 3º terço, o 1º quarto pro 2º terço
                    torce = lambda x: t + c.dt * float(np.interp((x - t) / c.dt, [0, 0.25, 0.5, 0.75, 1], [0, 1 / 3, 2 / 3, 5 / 6, 1])) if t <= x < t + c.dt else x
                    for k, v in self.EV.items():
                        for q in range(marca.get(k, 0), len(v)): v[q] = (torce(v[q][0]),) + v[q][1:]
                    self.kicks[nk:] = [torce(x) for x in self.kicks[nk:]]
            ta, tz = self.tb(s['a']), self.tb(s['b'])
            if s.get('sobe'):                                         # subida: riser na seção inteira e rufo no fim
                fim = self.tb(s['b'] - s.get('sil', 0)); self.ev('fx', ta, S.subida, fim - ta, 0.5 + 0.4 * (s.get('sobe') is True or s.get('sobe') > 1))
                if kit in ROLO:
                    r0 = max(s['a'], s['b'] - s.get('sil', 0) - 2 * self.n); t0 = self.tb(r0); nn = 32
                    for i in range(nn): fr = i / nn; self.ev('rufo', t0 + (fim - t0) * fr ** 0.8, S.caixa, 0.15 + 0.85 * fr ** 1.4)
            if s.get('bate'):                                         # impacto e prato na entrada da seção
                self.ev('fx', ta, S.impacto, float(s['bate'])); self.ev('pratos', ta, S.prato, 0.7 * float(s['bate']))
        if self.extra: self.extra(self)
        self.kicks.sort()
    # ------------------------------------------------------------ render e mix
    def _render(self, nome):
        x = np.zeros((self._NA, 2), dtype=F32)
        for t0, fn, args, pan, g in self.EV.pop(nome, []):
            y = np.asarray(fn(*args), dtype=F32)
            if y.ndim == 2: i = int(t0 * SR); k = min(len(y), self._NA - i); x[i:i + k] += y[:k] * g
            else: S.somar(x, y, t0, pan, g)
        return x
    @staticmethod
    def _ref(x, ref_db):
        k = int(0.1 * SR); en = np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x), k)])
        ativo = en[en > 0.01 * en.max()] if en.max() > 0 else en
        return 10 ** (ref_db / 20) / (np.sqrt(np.mean(ativo)) + 1e-12) if len(ativo) else 0.0
    def _le(self, arq):
        y = np.zeros((self._NA, 2), dtype=F32); i = int(self.OFF * SR)
        x, _ = sf.read(str(self.dados / arq), dtype='float32'); n = min(len(x), self._NA - i); y[i:i + n] = x[:n]; return y
    def descricao(self):
        """descricao-youtube.txt: título, resumo, capítulos (as seções com 'cap', em m:ss) e créditos — o Estúdio lê os capítulos daqui"""
        caps = [f"{int(self.tb(s['a']) // 60)}:{int(self.tb(s['a']) % 60):02d} {s['cap']}" for s in self.secoes if s.get('cap')]
        if caps and not caps[0].startswith('0:00'): caps.insert(0, '0:00 ' + (self.secoes[0].get('cap') or 'Início'))
        (self.dados.parent / 'descricao-youtube.txt').write_text('\n\n'.join(x for x in (self.titulo, self.resumo, '\n'.join(caps), self.credito) if x) + '\n')
    def fazer(self, saida):
        mmss = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'
        self.descricao()
        if str(saida) == '--descricao': return
        if self.intro and self.secoes[0]['a'] >= 0: raise SystemExit('a intro pede uma seção começando em −intro')
        self._eventos()
        print(f'{self.DUR:.0f} s ({self.DUR / 60:.1f} min); a gravação entra em {self.OFF:.2f} s', flush=True)
        for s in self.secoes: print(f"  {mmss(self.tb(s['a']))}  {s['nome']:10s} R {s['a']}–{s['b']}  {s.get('kit') or '-':9s} v{s.get('v', 0)}")
        print('eventos:', {k: len(v) for k, v in self.EV.items()}, flush=True)
        NA = self._NA = int(self.DUR * SR) + SR; TT = self._TT = np.arange(NA) / SR
        def curva(p):
            xs, ys = zip(*sorted(p)); return np.exp(np.interp(TT, xs, np.log(ys))).astype(F32)
        CALA = np.ones(NA, dtype=F32)
        for a, b in self.sils:
            i0, i1 = int(a * SR), int(b * SR); CALA[i0:i0 + 300] = np.linspace(1, 0, 300); CALA[i0 + 300:i1] = 0
        VP = {0: 0.0, 1: 0.6, 2: 0.85, 3: 1.0}
        MUDO = CALA * self.rampa('vp', lambda s: (VP[s.get('v', 0)] * (0.8 if s.get('sobe') else 1), VP[s.get('v', 0)]))
        C_ARP = curva([(0, 400)] + [x for s in self.secoes for x in (
            (self.tb(s['a']) + 0.01, s.get('corte', ({0: 400, 1: 700, 2: 2600, 3: 6500}[s.get('v', 0)],) * 2)[0] * (0.35 if s.get('sobe') else 1)),
            (self.tb(s['b']) - 0.01, s.get('corte', ({0: 400, 1: 1200, 2: 3200, 3: 7500}[s.get('v', 0)],) * 2)[-1] * (2.2 if s.get('sobe') else 1)))] + [(self.DUR, 400)])
        GATE = np.ones(NA, dtype=F32); PAD = np.array([1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1], dtype=F32)
        for k, (a, b) in enumerate(self.gate_jan):
            i0, i1 = int(a * SR), min(NA, int(b * SR)); x = (TT[i0:i1] - a) / (b - a) * 16
            GATE[i0:i1] = PAD[(x.astype(int)) % 16] * ((x % 1) < 0.78)
        GATE = np.clip(S.lp(GATE.astype(np.float64), 250), 0, 1).astype(F32)
        sc = lambda x, prof, solta=0.12: S.sidechain(x, self.kicks, prof, solta).astype(F32) if self.kicks else x
        # --- a voz, 1:1
        print('voz…', flush=True)
        voz = self._le('vocals.wav')
        h = int(0.05 * SR); en = np.array([np.mean(voz[i:i + h] ** 2) for i in range(0, NA, h)])
        gv = np.repeat((10 * np.log10(en + 1e-12) > -55).astype(F32), h)[:NA]
        gv = np.convolve(gv, np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same').astype(F32)
        voz = S.pico(S.hp(voz * gv[:, None], 90), 3000, 2.5, 0.8).astype(F32)
        nv = np.sqrt(S.lp(np.mean(voz ** 2, 1).astype(np.float64), 6).clip(1e-10)); ref = np.percentile(nv[nv > 0.05 * nv.max()], 70)
        voz = (voz * np.minimum(2.0, (nv / ref) ** -0.4)[:, None]).astype(F32)
        cont = np.clip(np.log10(nv[::441] / ref + 1e-6) * 2 + 1, 0, 1); cont = np.convolve(cont, np.ones(25) / 25, 'same')
        DUCK = np.interp(np.arange(NA) / SR * 100, np.arange(len(cont)), cont).astype(F32); del nv
        duck = lambda x, prof: x * (1 - prof * DUCK)[:, None]
        mix = np.zeros((NA, 2), dtype=F32); envio = np.zeros_like(mix)
        def entra(x, ref_db, rev=0.0, pista=True):
            nonlocal mix, envio
            x = np.asarray(x, dtype=F32); g = self._ref(x, ref_db)
            if not g: return
            x = x * F32(g)
            if pista: x *= MUDO[:, None]
            mix += x
            if rev: envio += rev * x
        print('faixas…', flush=True)
        voz = voz * F32(self._ref(voz, self.voz_db)); mix += voz
        sala_voz = (S.reverb(voz, seg=3.2, escuro=6200, pre=0.045) * 0.3).astype(F32)
        if any(s.get('eco') for s in self.secoes):
            eco = voz * self.rampa('eco', lambda s: 0.0)[:, None]
            sala_voz += (S.delay_pingpong(eco, 1.5 * self.per0, 0.5, corte=3000) * 0.45).astype(F32); del eco
        del voz
        # --- a banda: os stems; o kit que substitui baixo/bateria tira os da gravação no groove
        def nivel_stem(stem):
            def f(s):
                b = s.get('banda')
                if isinstance(b, dict) and stem in b: return b[stem]
                if b == 'toda': return 1.0
                fora = s.get('kit') and s.get('v', 0) >= 2 and stem in SUBSTITUI.get(s['kit'], ())
                return 0.0 if fora else (1.0 if stem != 'other' else (0.85 if s.get('v', 0) >= 2 else 1.0))
            return f
        banda = np.zeros((NA, 2), dtype=F32)
        for stem in ('other', 'drums', 'bass'):
            x = self._le(stem + '.wav'); banda += x * self.rampa('_', nivel_stem(stem))[:, None]; del x
        cala_b = CALA if not any(s.get('sil_banda') is False for s in self.secoes) else np.ones(NA, dtype=F32)
        entra(banda * cala_b[:, None], self.banda_db, 0.12, pista=False); del banda
        if self.vinil_db is not None:
            x = vinil(self.DUR); entra(np.pad(x, ((0, NA - len(x)), (0, 0))), self.vinil_db, pista=False); del x
        PROC = dict(
            arp=lambda x: duck(sc(S.lp_var(S.hp(x, 200), C_ARP, q=1.5), 0.45), 0.4),
            pad=lambda x: duck(sc(S.lp(x, 4500), 0.5), 0.45), gate=lambda x: duck(sc(S.hp(x, 150), 0.35) * GATE[:, None], 0.4),
            coro=lambda x: sc(S.hp(S.formante_aah(x), 200), 0.4), rhodes=lambda x: duck(sc(S.lp(x, 3200), 0.25), 0.35),
            cordas=lambda x: duck(sc(S.lp(S.hp(x, 180), 5000), 0.2), 0.3),
            lead=lambda x: duck(sc(S.delay_pingpong(S.hp(x, 250), 0.75 * self.per0, 0.28, corte=5000), 0.4), 0.35),
            tema=lambda x: duck(S.lp(S.hp(x, 300), 4500), 0.3), extra=lambda x: duck(x, 0.3),
            acid=lambda x: duck(sc(S.hp(x, 120), 0.6, 0.08), 0.3), baixo=lambda x: sc(S.lp(x, 2500), 0.85, 0.08),
            sub=lambda x: sc(S.lp(x, 240), 0.5, 0.12), reese=lambda x: sc(S.lp(x, 900), 0.6, 0.1), bumbof=lambda x: S.lp(x, 300),
            fx=lambda x: S.lp(x, 9000), chimbal=lambda x: S.lp(x, 11000))
        for nome in list(self.EV):
            ref_db, rev = self.niveis.get(nome, (-20, 0.2)); x = self._render(nome)
            entra(PROC.get(nome, lambda y: y)(x), ref_db, rev); del x
        print('sala…', flush=True)
        entra(S.reverb(envio, seg=3.5, escuro=6800, pre=0.03) * CALA[:, None], -19.5, pista=False); del envio
        mix += sala_voz; del sala_voz
        VG = {0: 0.75, 1: 0.72, 2: 0.88, 3: 1.0}
        mix *= self.rampa('vg', lambda s: (VG[s.get('v', 0)], VG[s.get('v', 0)] * (1.08 if s.get('sobe') else 1)))[:, None]
        mix = S.master(mix.astype(np.float64))
        out = (mix * 32767 * 0.9).astype(np.int16)
        w = wave.open(str(saida), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
        print('ok', saida, f'{len(out) / SR:.1f} s; pico {np.abs(mix).max():.2f}')
        db = lambda a, b: 10 * np.log10(np.mean(mix[int(a * SR):int(b * SR)] ** 2) + 1e-12)
        for s in self.secoes: print(f"  {mmss(self.tb(s['a']))} {s['nome']:10s} {db(self.tb(s['a']) + 0.02, min(self.DUR, self.tb(s['b'])) - 0.02):6.1f} dB")
        for a, b in self.sils: print(f'  silêncio {mmss(a)} {db(a + 0.03, b - 0.02):6.1f} dB')
