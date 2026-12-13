"""Fala sintetizada: o Kokoro (pt-br, local; modelo em vozes/kokoro, fora do git) e o SUSSURRO feito em cima dela.
Sussurro = o timbre da fala (envelope espectral, alisado pelo cepstro pra tirar os harmônicos) aplicado em ruído:
sem altura nenhuma, só ar e articulação. Vozes pt-br: pm_alex, pm_santa (homens), pf_dora (mulher)."""
import pathlib
import numpy as np
from scipy.signal import stft, istft, resample_poly
SR = 44100
_K = pathlib.Path(__file__).resolve().parents[1] / 'vozes/kokoro'
_TTS = None; _RNG = np.random.default_rng(42)


def sussurro(x, sr, coefs=36, formante=1.0):
    f, t, X = stft(x, sr, nperseg=1024, noverlap=768)
    c = np.fft.irfft(np.log(np.abs(X) + 1e-7), axis=0); c[coefs:-coefs] = 0
    env = np.exp(np.fft.rfft(c, axis=0).real)
    if formante != 1.0:                               # desloca os formantes (pessoa maior / menor)
        env = np.stack([np.interp(f / formante, f, env[:, i]) for i in range(env.shape[1])], 1)
    en = np.sqrt(np.mean(env ** 2, axis=0, keepdims=True)) + 1e-9
    env = env / en * en ** 0.75                       # sussurro tem menos diferença entre vogal e consoante
    inc = np.clip((f / 500.0) ** 1.2, 0.02, 1.0) * (1 + 0.6 * np.clip((f - 1500) / 3000, 0, 1))
    R = (_RNG.standard_normal(X.shape) + 1j * _RNG.standard_normal(X.shape)) / np.sqrt(2)
    return istft(env * inc[:, None] * R, sr, nperseg=1024, noverlap=768)[1][:len(x)]


def robo(x, sr, f0=110.0, coefs=40, formante=1.0, ar=0.12, desafina=0.006):
    """fala → voz de MÁQUINA (vocoder): o timbre da fala aplicado numa serra de altura fixa (monótona, sem entonação),
    com um pouco de ruído pra as consoantes não sumirem. f0 = a nota do robô."""
    f, t, X = stft(x, sr, nperseg=1024, noverlap=768)
    c = np.fft.irfft(np.log(np.abs(X) + 1e-7), axis=0); c[coefs:-coefs] = 0
    env = np.exp(np.fft.rfft(c, axis=0).real)
    if formante != 1.0: env = np.stack([np.interp(f / formante, f, env[:, i]) for i in range(env.shape[1])], 1)
    n = len(x); tt = np.arange(n) / sr; port = np.zeros(n)
    for d in (-desafina, 0.0, desafina):                 # três serras limitadas em banda, levemente desafinadas
        for h in range(1, int(sr / 2 / f0)): port += np.sin(2 * np.pi * f0 * (1 + d) * h * tt + h * d * 50) / h
    port = port / np.abs(port).max()
    _, _, P = stft(port, sr, nperseg=1024, noverlap=768)
    R = (_RNG.standard_normal(X.shape) + 1j * _RNG.standard_normal(X.shape)) / np.sqrt(2)
    agudo = np.clip((f - 2500) / 2500, 0, 1)[:, None]    # o ruído só em cima (s, f, ch)
    P = P / (np.abs(P).mean() + 1e-9); Y = env * (P * (1 - 0.5 * agudo) + ar * R * (0.3 + 3 * agudo))
    return istft(Y, sr, nperseg=1024, noverlap=768)[1][:n]


def falar(texto, voz='pm_alex', vel=1.0, sussurrar=True, formante=1.0, lingua='pt-br', maquina=None, limpo=0.0):
    """→ mono a 44,1 kHz, pico 0,8.  maquina = altura em Hz pra voz de robô (ignora sussurrar);
    limpo = quanto da fala natural fica junto do vocoder (0..1): mais limpo = mais fácil de entender, com eco metálico curto"""
    global _TTS
    if _TTS is None:
        from kokoro_onnx import Kokoro
        _TTS = Kokoro(str(_K / 'kokoro-v1.0.onnx'), str(_K / 'voices-v1.0.bin'))
    x, sr = _TTS.create(texto, voice=voz, speed=vel, lang=lingua)
    if maquina:
        r = robo(x, sr, f0=maquina, formante=formante); r = r / (np.abs(r).max() + 1e-9); x = x / (np.abs(x).max() + 1e-9)
        x = limpo * x + (1 - limpo) * r
        if limpo > 0:                                    # pente curto (7 e 11 ms): o "metal" do robô sem borrar as palavras
            for d, g in ((int(0.007 * sr), 0.45), (int(0.011 * sr), 0.3)): y = x.copy(); y[d:] += g * x[:-d]; x = y
    elif sussurrar: x = sussurro(x, sr, formante=formante)
    x = resample_poly(x, SR, sr)
    return x / (np.abs(x).max() + 1e-9) * 0.8
