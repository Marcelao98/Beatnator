# instrumentos de rave copiados da God-Shattering v2 (arranjo_v2.py): hoover, stab, sirene, bumbo_rave
def hoover(m, dur, vel=1.0, sobe=7.0):
    """o hoover de rave: serras desafinadas em largura variável, o pitch subindo no ataque e uma oitava abaixo junto"""
    n = int((dur + 0.25) * S.SR); tt = np.arange(n) / S.SR
    f = S.mtof(m) * 2 ** (-sobe * np.exp(-tt / 0.045) / 12) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * tt) * np.minimum(1, tt / 0.4))
    L = np.zeros(n); R = np.zeros(n)
    for k, o in enumerate((-0.32, -0.18, -0.06, 0.06, 0.18, 0.32)):
        larg = 0.5 + 0.38 * np.sin(2 * np.pi * (0.7 + 0.23 * k) * tt + k)
        x = S.serra(f * 2 ** (o / 12), n) + 0.6 * S.quadrada(f * 2 ** (o / 12), n, float(np.mean(larg)))
        x += 0.7 * S.serra(f / 2 * 2 ** (-o / 12), n)
        if k % 2: L += x
        else: R += x
    x = np.stack([L, R], 1) / 6
    x = S.lp(x, 3800)
    env = S.adsr(n, 0.008, 0.25, 0.85, 0.12, dur)
    return np.tanh(1.8 * x * env[:, None]) * vel
def stab(pcs, vel=1.0, dur=0.16):
    """rave stab: acorde de órgão + serra, curto e seco (a 'pedrada')"""
    n = int((dur + 0.12) * S.SR); tt = np.arange(n) / S.SR; x = np.zeros(n)
    for m in pcs:
        f = S.mtof(m)
        x += S.serra(f * 1.003, n) + S.serra(f * 0.997, n) + 0.8 * S.quadrada(f * 2, n) + 0.5 * S.seno(f / 2, n)
    x = S.lp(x / len(pcs), 5000)
    env = np.minimum(1, tt / 0.002) * np.where(tt < dur, np.exp(-tt / 0.18), np.exp(-dur / 0.18) * np.exp(-(tt - dur) / 0.03))
    return np.tanh(1.5 * x * env) * vel
def sirene(seg, m0=54, vel=1.0):
    """hoover subindo uma oitava e meia: a sirene antes do drop"""
    n = int(seg * S.SR); tt = np.arange(n) / S.SR; fr = tt / seg
    f = S.mtof(m0 + 18 * fr ** 1.6)
    x = sum(S.serra(f * 2 ** (o / 12), n) for o in (-0.3, -0.1, 0.1, 0.3)) / 4 + 0.6 * S.serra(f / 2, n)
    return np.tanh(1.5 * S.lp_var(x[:, None], 2500 + 5000 * fr, q=1.5)[:, 0]) * np.minimum(1, fr * 3) ** 2 * vel
def bumbo_rave(vel=1.0):
    """bumbo de hard trance de rave: mais estalo, mais drive e uma cauda que zumbe"""
    n = int(0.42 * S.SR); tt = np.arange(n) / S.SR
    f = 48 + 260 * np.exp(-tt / 0.016)
    x = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.exp(-tt / 0.2)
    x += 0.7 * S.hp(RNG.standard_normal(n), 3000) * np.exp(-tt / 0.004)
    return np.tanh(5.0 * x) / np.tanh(5.0) * vel
