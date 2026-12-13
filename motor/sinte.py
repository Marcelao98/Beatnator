"""Motor de síntese do A Beat of Hope: osciladores, envelopes, filtros, bateria e efeitos, tudo em numpy/scipy.
Cada instrumento renderiza notas numa "faixa" (np.array estéreo, 44,1 kHz); os efeitos agem na faixa inteira.
Nada de sample: tudo sai de matemática (mesma filosofia do Retronator, mas sem o chip)."""
import numpy as np
from scipy.signal import butter, sosfilt, oaconvolve, lfilter

SR = 44100
RNG = np.random.default_rng(7)


def mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, dtype=float) - 69) / 12)


def faixa(seg):
    return np.zeros((int(seg * SR) + SR, 2))


def somar(dst, sinal, t0, pan=0.0, ganho=1.0):
    """soma um sinal mono ou estéreo em dst a partir de t0 segundos; pan -1 (esq) .. +1 (dir), lei de potência"""
    i = int(round(t0 * SR))
    if i >= len(dst):
        return
    if sinal.ndim == 1:
        e, d = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        sinal = np.stack([sinal * e * 1.414, sinal * d * 1.414], 1)
    n = min(len(sinal), len(dst) - i)
    dst[i:i + n] += sinal[:n] * ganho


# ---------------------------------------------------------------- osciladores
def _fase(freq, n):
    f = np.broadcast_to(np.asarray(freq, dtype=float), (n,)) if np.ndim(freq) == 0 else np.asarray(freq, float)[:n]
    fase = (np.cumsum(f) / SR + RNG.random()) % 1.0
    return fase, f / SR


def serra(freq, n):
    """dente de serra com PolyBLEP (sem o chiado de aliasing)"""
    t, dt = _fase(freq, n)
    y = 2 * t - 1
    m = t < dt
    x = t[m] / dt[m]; y[m] -= x + x - x * x - 1
    m = t > 1 - dt
    x = (t[m] - 1) / dt[m]; y[m] -= x * x + x + x + 1
    return y


def quadrada(freq, n, largura=0.5):
    t, dt = _fase(freq, n)
    y = np.where(t < largura, 1.0, -1.0)
    for borda, s in ((0.0, 1), (largura, -1)):
        u = (t - borda) % 1.0
        m = u < dt
        x = u[m] / dt[m]; y[m] += s * -(x + x - x * x - 1)
        m = u > 1 - dt
        x = (u[m] - 1) / dt[m]; y[m] += s * -(x * x + x + x + 1)
    return y


def seno(freq, n):
    t, _ = _fase(freq, n)
    return np.sin(2 * np.pi * t)


def vibrato(f0, n, atraso=0.35, taxa=5.2, semitons=0.25):
    tt = np.arange(n) / SR
    prof = np.clip((tt - atraso) / 0.4, 0, 1) * semitons
    return f0 * 2 ** (prof * np.sin(2 * np.pi * taxa * tt) / 12)


def adsr(n, a, d, s, r, nota_s):
    """envelope; nota_s = quanto tempo a nota fica 'apertada' (o resto de n é o release)"""
    tt = np.arange(n) / SR
    e = np.where(tt < a, tt / max(a, 1e-4), s + (1 - s) * np.exp(-(tt - a) / max(d, 1e-4)))
    solta = tt >= nota_s
    if solta.any():
        nivel = float(e[min(n - 1, int(nota_s * SR))]) if int(nota_s * SR) < n else float(e[-1])
        e[solta] = nivel * np.exp(-(tt[solta] - nota_s) / max(r, 1e-4))
    return e


# ---------------------------------------------------------------- filtros
def lp(x, fc, ordem=2):
    sos = butter(ordem, min(fc, SR * 0.45), 'low', fs=SR, output='sos')
    return sosfilt(sos, x, axis=0)


def hp(x, fc, ordem=2):
    sos = butter(ordem, fc, 'high', fs=SR, output='sos')
    return sosfilt(sos, x, axis=0)


def bp(x, f1, f2, ordem=2):
    sos = butter(ordem, [f1, min(f2, SR * 0.45)], 'band', fs=SR, output='sos')
    return sosfilt(sos, x, axis=0)


def pico(x, f0, ganho_db, q):
    A = 10 ** (ganho_db / 40); w0 = 2 * np.pi * f0 / SR; al = np.sin(w0) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w0), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w0), 1 - al / A])
    return lfilter(b / a[0], a / a[0], x, axis=0)


def lp_var(x, fc_curva, q=0.9, bloco=256):
    """passa-baixa ressonante com corte variando no tempo (filtro de 'sweep'), em blocos com estado"""
    y = np.zeros_like(x); zi = np.zeros((2, x.shape[1])) if x.ndim == 2 else np.zeros(2)
    for i in range(0, len(x), bloco):
        fc = float(min(fc_curva[min(i, len(fc_curva) - 1)], SR * 0.45))
        w0 = 2 * np.pi * fc / SR; al = np.sin(w0) / (2 * q); c = np.cos(w0)
        b = np.array([(1 - c) / 2, 1 - c, (1 - c) / 2]); a = np.array([1 + al, -2 * c, 1 - al])
        if x.ndim == 2:
            for ch in range(x.shape[1]):
                y[i:i + bloco, ch], zi[:, ch] = lfilter(b / a[0], a / a[0], x[i:i + bloco, ch], zi=zi[:, ch])
        else:
            y[i:i + bloco], zi = lfilter(b / a[0], a / a[0], x[i:i + bloco], zi=zi)
    return y


# ---------------------------------------------------------------- instrumentos melódicos
def supersaw(f0, n, vozes=7, detune=0.18, mix_lados=0.7):
    """o 'supersaw' do trance: 7 serras desafinadas, espalhadas no estéreo"""
    offs = np.linspace(-1, 1, vozes) * detune
    L = np.zeros(n); R = np.zeros(n)
    for k, o in enumerate(offs):
        s = serra(f0 * 2 ** (o / 12), n) * (1.0 if k == vozes // 2 else mix_lados)
        p = (k / (vozes - 1)) * 2 - 1
        L += s * np.cos((p + 1) * np.pi / 4); R += s * np.sin((p + 1) * np.pi / 4)
    return np.stack([L, R], 1) / vozes * 1.6


def nota_pad(m, dur, vel=1.0, ataque=0.6, release=1.6):
    n = int((dur + release) * SR)
    s = supersaw(mtof(m), n, vozes=5, detune=0.12)
    return s * adsr(n, ataque, 1.0, 0.85, release / 3, dur)[:, None] * vel


def nota_coro(m, dur, vel=1.0):
    """voz de coro: serra com vibrato (o formante 'aah' é aplicado na faixa inteira, depois)"""
    rel = 0.5
    n = int((dur + rel) * SR)
    f = vibrato(mtof(m), n)
    s = 0.6 * serra(f * 2 ** (0.06 / 12), n) + 0.6 * serra(f * 2 ** (-0.06 / 12), n)
    return s * adsr(n, 0.12, 0.4, 0.9, rel / 3, dur) * vel


def formante_aah(x):
    """'aah' de coro: três formantes (730, 1090, 2440 Hz) somados, com um pouco do som seco"""
    return 0.25 * x + 1.0 * bp(x, 600, 900) + 0.6 * bp(x, 950, 1300) + 0.35 * bp(x, 2200, 2800) + 0.15 * bp(x, 3000, 3600)


def nota_pluck(m, vel=1.0, decai=0.22):
    """pluck do arpejo: serra + quadrada, filtro abrindo e fechando rápido (os 'suspiros' dos violinos)"""
    n = int(1.2 * SR)
    f = mtof(m)
    s = 0.6 * serra(f, n) + 0.4 * quadrada(f * 1.003, n, 0.3)
    tt = np.arange(n) / SR
    corte = 300 + 5200 * np.exp(-tt / decai)
    s = lp_var(s[:, None], corte, q=1.4)[:, 0]
    return s * np.exp(-tt / (decai * 2.2)) * vel


def nota_baixo(m, dur, vel=1.0):
    """baixo 'rolante' do melodic techno: sub senoidal + serra fechada, curtinho"""
    n = int((dur + 0.05) * SR)
    f = mtof(m)
    tt = np.arange(n) / SR
    s = 0.9 * seno(f, n) + 0.45 * lp_var(serra(f, n)[:, None], 420 + 900 * np.exp(-tt / 0.05), q=0.8, bloco=128)[:, 0]
    env = np.minimum(1, tt / 0.004) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.015)) * np.exp(-tt / 0.35)
    return np.tanh(1.6 * s * env) * vel


def nota_lead(m, dur, vel=1.0):
    n = int((dur + 0.6) * SR)
    s = supersaw(vibrato(mtof(m), n, atraso=0.25, semitons=0.18), n, vozes=7, detune=0.22)
    tt = np.arange(n) / SR
    s = lp(s, 6500)
    return s * adsr(n, 0.01, 0.3, 0.8, 0.2, dur)[:, None] * vel


def nota_acid(m, dur, vel=1.0, acento=False, corte=900):
    """escala/arpejo rápido (as cordas do Dies irae): serra com passa-baixa ressonante que abre no ataque, estilo 303"""
    n = int((dur + 0.08) * SR)
    s = serra(mtof(m), n)
    tt = np.arange(n) / SR
    fc = corte * (1 + (5.0 if acento else 2.5) * np.exp(-tt / (0.09 if acento else 0.05)))
    s = lp_var(s[:, None], fc, q=4.0 if acento else 2.8, bloco=64)[:, 0]
    env = np.minimum(1, tt / 0.002) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.02))
    return np.tanh(2.2 * s * env) * vel


def nota_arco(m, dur, vel=1.0):
    """cordas (trêmulos e notas longas): duas serras com vibrato leve, ataque curto, filtradas"""
    n = int((dur + 0.15) * SR)
    f = vibrato(mtof(m), n, atraso=0.1, taxa=6.0, semitons=0.12)
    s = 0.5 * serra(f * 2 ** (0.08 / 12), n) + 0.5 * serra(f * 2 ** (-0.08 / 12), n)
    return lp(s, 3200) * adsr(n, 0.008, 0.08, 0.75, 0.04, dur) * vel


def nota_martelo(ms, vel=1.0, dur=0.55):
    """acorde-martelo (o tutti dos c. 1–2 do Dies irae): supersaw cheio + sub + estalo de ruído, saturado"""
    n = int((dur + 0.6) * SR); tt = np.arange(n) / SR
    s = np.zeros((n, 2))
    for m in ms:
        s += supersaw(mtof(m), n, vozes=7, detune=0.25)
    s = lp_var(s, 900 + 9000 * np.exp(-tt / 0.12), q=1.2, bloco=128) / max(1, len(ms)) ** 0.7
    sub = np.sin(2 * np.pi * mtof(min(ms) % 12 + 24) * tt) * np.exp(-tt / 0.5)
    ru = bp(RNG.standard_normal(n), 400, 6000) * np.exp(-tt / 0.03)
    s = s + (0.9 * sub + 0.5 * ru)[:, None]
    env = np.where(tt < dur, np.exp(-tt / 0.9), np.exp(-dur / 0.9) * np.exp(-(tt - dur) / 0.12))
    return np.tanh(1.8 * s * env[:, None]) * vel


def nota_metais(m, dur, vel=1.0):
    """metais (trompetes/trombones da orquestra): serra com o filtro abrindo no ataque — quanto mais forte, mais brilho"""
    n = int((dur + 0.25) * SR); tt = np.arange(n) / SR
    f = vibrato(mtof(m), n, atraso=0.4, taxa=5.0, semitons=0.08)
    s = 0.55 * serra(f * 2 ** (0.04 / 12), n) + 0.55 * serra(f * 2 ** (-0.04 / 12), n)
    env = adsr(n, 0.035, 0.25, 0.8, 0.08, dur)
    fc = 500 + (1500 + 4500 * vel) * (0.55 + 0.45 * np.exp(-tt / 0.15)) * np.minimum(1, tt / 0.04 + 0.3)
    s = lp_var(s[:, None], fc, q=0.8, bloco=128)[:, 0]
    return np.tanh(1.4 * s * env) * vel


def timpano(m, vel=1.0):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    f = mtof(m)
    s = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt) * np.exp(-tt / 0.2)
         + 0.25 * np.sin(2 * np.pi * f * 1.99 * tt) * np.exp(-tt / 0.12)) * np.exp(-tt / 0.6)
    s += lp(RNG.standard_normal(n), 1500) * np.exp(-tt / 0.012) * 0.5
    return np.tanh(1.5 * s) * vel


# ---------------------------------------------------------------- "guitarra" (industrial/metal): fonte limpa, distorcida na faixa
def nota_guitarra(m, dur, vel=1.0, mute=False, quinta=True):
    """power chord (fundamental + 5ª + 8ª) de serras e quadradas desafinadas; mute = palm mute (curto e abafado).
    Sai LIMPO: a distorção vai na faixa inteira (distorcao), como um amp, pra soar como guitarra e não como synth"""
    n = int((dur + (0.03 if mute else 0.12)) * SR); tt = np.arange(n) / SR
    ms = [m, m + 7, m + 12] if quinta else [m, m + 12]
    s = np.zeros(n)
    for k, x in enumerate(ms):
        f = mtof(x) * 2 ** ((0.05 if k % 2 else -0.05) / 12)
        s += (0.6 * serra(f, n) + 0.4 * quadrada(f * 1.002, n, 0.42)) * (1.0 if k < 2 else 0.6)
    if mute:
        s = lp_var(s[:, None], 300 + 2200 * np.exp(-tt / 0.02), q=0.9, bloco=64)[:, 0]
        env = np.minimum(1, tt / 0.002) * np.exp(-tt / 0.09) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.01))
    else:
        env = np.minimum(1, tt / 0.003) * (0.75 + 0.25 * np.exp(-tt / 0.15)) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.04))
    return s * env * vel


def nota_solo(m, dur, vel=1.0, vib=True):
    """voz de 'guitarra solo' (escalas, tremolo picking, o tema): serra + quadrada, limpa (distorcida na faixa)"""
    n = int((dur + 0.06) * SR); tt = np.arange(n) / SR
    f = vibrato(mtof(m), n, atraso=0.3, taxa=5.5, semitons=0.3) if vib and dur > 0.4 else mtof(m)
    s = 0.6 * serra(f, n) + 0.5 * quadrada(f * 1.003, n, 0.35)
    env = np.minimum(1, tt / 0.002) * (0.7 + 0.3 * np.exp(-tt / 0.06)) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.015))
    return s * env * vel


def distorcao(x, ganho=25.0, tom=5000, grave=90):
    """amp de metal: corta o grave embolado, empurra os médios, satura assimétrico, 'caixa' 4x12 (passa-baixa) e
    um vale nos médios-graves; o nível de entrada é normalizado (a distorção não depende do volume da faixa)"""
    x = hp(x, grave)
    x = pico(x, 900, 5, 0.7)
    x = x / (np.percentile(np.abs(x), 99.5) + 1e-9)
    y = np.tanh(ganho * x + 0.25) - np.tanh(0.25)
    y = lp(y, tom, 4)
    y = pico(y, 450, -5, 1.0)
    return hp(y, 70)


# ---------------------------------------------------------------- bateria
def bumbo_metal(vel=1.0):
    """bumbo de metal: curto, com muito ataque (o 'click' do batedor) e pouca cauda"""
    n = int(0.3 * SR); tt = np.arange(n) / SR
    f = 55 + 160 * np.exp(-tt / 0.012)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.13)
    s += 0.6 * bp(RNG.standard_normal(n), 2500, 7000) * np.exp(-tt / 0.004)
    return np.tanh(2.5 * s) / np.tanh(2.5) * vel


def caixa_pesada(vel=1.0):
    """caixa industrial: corpo + esteira e 'gated reverb' (uma sala que é cortada seca, à la anos 80/industrial)"""
    n = int(0.45 * SR); tt = np.arange(n) / SR
    s = 0.8 * np.sin(2 * np.pi * np.cumsum(180 + 60 * np.exp(-tt / 0.01)) / SR) * np.exp(-tt / 0.06)
    s += bp(RNG.standard_normal(n), 1200, 9000) * np.exp(-tt / 0.09)
    ir = RNG.standard_normal(int(0.26 * SR)) * np.linspace(1, 0.6, int(0.26 * SR))
    sala = oaconvolve(s, ir)[:n] * 0.06
    gate = np.where(tt < 0.27, 1.0, np.exp(-(tt - 0.27) / 0.008))
    return np.tanh(1.8 * (s + sala * gate)) * vel


def metal_golpe(vel=1.0, f0=420.0):
    """golpe de metal (bigorna/chapa): parciais inarmônicos + ruído — a percussão do industrial"""
    n = int(0.8 * SR); tt = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt / d) for r, a, d in
            ((1, 1, 0.35), (2.76, 0.7, 0.25), (5.4, 0.5, 0.15), (8.93, 0.35, 0.08), (13.3, 0.2, 0.05)))
    s += hp(RNG.standard_normal(n), 3000) * np.exp(-tt / 0.02)
    return np.tanh(1.5 * s) * vel * 0.6


def tom(m, vel=1.0):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    f = mtof(m) * (1 + 0.5 * np.exp(-tt / 0.03))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.25) + 0.3 * lp(RNG.standard_normal(n), 2000) * np.exp(-tt / 0.01)
    return np.tanh(1.6 * s) * vel


def fita_parando(x, seg):
    """'tape stop': os últimos seg segundos desaceleram até parar (o mundo acabando)"""
    i0 = len(x) - int(seg * SR)
    vel = np.linspace(1, 0, len(x) - i0) ** 1.3
    pos = i0 + np.cumsum(vel)
    y = x.copy()
    for c in range(x.shape[1]):
        y[i0:, c] = np.interp(pos, np.arange(len(x)), x[:, c])
    y[i0:] *= np.linspace(1, 0, len(x) - i0)[:, None] ** 0.5
    return y


def bumbo_duro(vel=1.0):
    """bumbo de hard techno: corpo mais grave e longo, saturado, com estalo"""
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = 50 + 190 * np.exp(-tt / 0.022)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.24)
    s += 0.5 * hp(RNG.standard_normal(n), 2000) * np.exp(-tt / 0.003)
    return np.tanh(3.2 * s) / np.tanh(3.2) * vel


def gran_cassa(vel=1.0):
    """a gran cassa do Verdi: tambor enorme e grave, pele solta, cauda longa"""
    n = int(1.2 * SR); tt = np.arange(n) / SR
    f = 40 + 45 * np.exp(-tt / 0.07)
    corpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.45)
    pele = lp(RNG.standard_normal(n), 1800) * np.exp(-tt / 0.02) * 0.6
    return np.tanh(2.4 * (corpo + pele)) / np.tanh(2.4) * vel


def bumbo(vel=1.0):
    n = int(0.5 * SR); tt = np.arange(n) / SR
    f = 46 + 115 * np.exp(-tt / 0.035)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.32)
    s += 0.35 * lp(RNG.standard_normal(n), 3500) * np.exp(-tt / 0.004)          # o "clique"
    return np.tanh(1.8 * s) * vel


def palma(vel=1.0):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    ru = bp(RNG.standard_normal(n), 900, 4000)
    env = sum(np.exp(-np.clip(tt - d, 0, None) / 0.006) * (tt >= d) for d in (0, 0.009, 0.018)) * 0.5
    env += np.exp(-np.clip(tt - 0.027, 0, None) / 0.09) * (tt >= 0.027)
    return ru * env * vel


def chimbal(aberto=False, vel=1.0):
    dur = 0.28 if aberto else 0.05
    n = int((dur + 0.05) * SR); tt = np.arange(n) / SR
    s = hp(RNG.standard_normal(n), 7000)
    return s * np.exp(-tt / (dur / 3)) * vel


def caixa(vel=1.0):
    n = int(0.22 * SR); tt = np.arange(n) / SR
    s = 0.5 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt / 0.05) + bp(RNG.standard_normal(n), 1500, 8000) * np.exp(-tt / 0.07)
    return s * vel


def prato(vel=1.0):
    n = int(3.0 * SR); tt = np.arange(n) / SR
    s = hp(RNG.standard_normal(n), 4500) * np.exp(-tt / 0.9)
    return np.stack([s, hp(RNG.standard_normal(n), 4500) * np.exp(-tt / 0.9)], 1) * vel * 0.6


def subida(seg, vel=1.0):
    """riser: ruído com filtro abrindo + volume crescendo"""
    n = int(seg * SR); tt = np.arange(n) / SR
    x = RNG.standard_normal((n, 2))
    corte = 300 * (40 ** (tt / seg))
    s = lp_var(hp(x, 200), corte, q=2.0)
    return s * (tt / seg)[:, None] ** 2 * vel


def impacto(vel=1.0):
    n = int(3.5 * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-tt / 0.4)) / SR) * np.exp(-tt / 1.2)
    return np.tanh(2 * sub) * vel


# ---------------------------------------------------------------- efeitos
def sidechain(x, batidas, prof=0.75, solta=0.18):
    """'pumping': o volume afunda em cada bumbo e volta"""
    g = np.ones(len(x))
    janela = int(solta * 2.5 * SR); tt = np.arange(janela) / SR
    curva = 1 - prof * np.exp(-tt / solta) * np.minimum(1, tt / 0.003 + 0.6)
    for b in batidas:
        i = int(b * SR)
        if i >= len(g): continue
        k = min(janela, len(g) - i)
        g[i:i + k] = np.minimum(g[i:i + k], curva[:k])
    return x * g[:, None]


def reverb(x, seg=4.0, pre=0.03, escuro=6000, larg=1.0):
    n = int(seg * SR); tt = np.arange(n) / SR
    ir = RNG.standard_normal((n, 2)) * np.exp(-tt / (seg / 6.9))[:, None]
    ir[:, 1] = larg * ir[:, 1] + (1 - larg) * ir[:, 0]
    ir = lp(ir, escuro)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir]) / np.sqrt(np.sum(ir ** 2) / 2)
    y = np.stack([oaconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return y


def delay_pingpong(x, atraso, retorno=0.45, repeticoes=6, corte=3500):
    y = x.copy(); d = int(atraso * SR); eco = x.copy()
    for k in range(1, repeticoes + 1):
        eco = lp(eco, corte) * retorno
        desl = np.zeros_like(x)
        if d * k < len(x):
            desl[d * k:] = eco[:len(x) - d * k][:, ::-1] if k % 2 else eco[:len(x) - d * k]
        y += desl
    return y


def master(x):
    """cola o mix: passa-alta no subgrave inútil, compressão suave e saturação (o limitador final é o loudnorm)"""
    x = hp(x, 28)
    nivel = np.sqrt(lp(x ** 2, 8).clip(1e-9))
    ganho = np.minimum(1, (nivel / (np.percentile(nivel, 90) + 1e-9)) ** -0.35)
    x = x * ganho
    x = x / (np.max(np.abs(x)) + 1e-9)
    return np.tanh(1.3 * x) / np.tanh(1.3)
