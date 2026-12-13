"""Voz sintetizada: roda um banco DiffSinger (ONNX) direto em Python, sem o OpenUtau.
Os bancos ficam em vozes/<Nome>/ (fora do git: as licenças proíbem redistribuir). Formato do Team BRAPA
(Apollo, Reo, Yohji): dsdur (duração dos fonemas) → dsmain/acoustic (mel) → dsvocoder (onda), 44,1 kHz, salto de 512.
A altura (f0) quem dá é quem chama: 'fala' = curva livre, sílaba a sílaba (rap, diálogo, grito);
'canto' = a nota firme com um vibrato leve.

Sílaba = (início em s, duração em s, altura MIDI ou (de, até), "fonemas BRAPA separados por espaço").
O início da sílaba é o início da VOGAL (as consoantes de ataque vêm antes, como na voz de verdade).
Fonemas: a ax an e en eh ae i in i0 o on oh u un u0 | y w | b ch d dj f g h hr j k l lh m n ng nh p r rh rr rw s sh
t v x z | SP (silêncio) AP (respiração) cl (parada glotal) vf (voz crepitante)."""
import json, pathlib
import numpy as np
import onnxruntime as ort
import yaml

SR = 44100; SALTO = 512; QPS = SR / SALTO
RAIZ = pathlib.Path(__file__).resolve().parents[1] / 'vozes'
VOGAIS = {'a', 'ax', 'an', 'e', 'en', 'eh', 'ae', 'i', 'in', 'i0', 'o', 'on', 'oh', 'u', 'un', 'u0'}
ESPECIAIS = {'SP', 'AP', 'cl', 'vf', 'xxx'}
_OPC = ort.SessionOptions(); _OPC.log_severity_level = 3


def _sessao(p):
    return ort.InferenceSession(str(p), _OPC, providers=['CPUExecutionProvider'])


class Voz:
    def __init__(self, nome, timbre=None, lingua='pt'):
        self.p = RAIZ / nome; self.lingua = lingua
        cfg = yaml.safe_load(open(self.p / 'dsconfig.yaml'))
        cd = yaml.safe_load(open(self.p / 'dsdur/dsconfig.yaml'))
        self.fon = json.load(open(self.p / cfg['phonemes'])); self.lng = json.load(open(self.p / cfg['languages']))
        self.fon_d = json.load(open(self.p / 'dsdur' / cd['phonemes'])); self.lng_d = json.load(open(self.p / 'dsdur' / cd['languages']))
        self.timbres = [pathlib.Path(s).name for s in cfg['speakers']]
        self.s_ling = _sessao(self.p / 'dsdur' / cd['linguistic']); self.s_dur = _sessao(self.p / 'dsdur' / cd['dur'])
        self.s_ac = _sessao(self.p / cfg['acoustic'])
        voc = yaml.safe_load(open(self.p / cfg['vocoder'] / 'vocoder.yaml'))
        self.s_voc = _sessao(self.p / cfg['vocoder'] / voc['model'])
        self.timbre(timbre or self.timbres[0])

    def timbre(self, t):
        """um timbre ('apollo-hard') ou uma mistura ({'apollo-hard': 0.6, 'apollo-bass': 0.4})"""
        mis = {t: 1.0} if isinstance(t, str) else t
        le = lambda pasta, k: np.fromfile(self.p / pasta / f'{k}.emb', dtype=np.float32)
        self.emb = sum(le('embeds', k) * w for k, w in mis.items())
        self.emb_d = sum(le('dsdur/embeds', k) * w for k, w in mis.items())
        return self

    def _ids(self, fones, tab, lng):
        ids, ls = [], []
        for f in fones:
            if f in ESPECIAIS: ids.append(tab[f]); ls.append(0)
            else: ids.append(tab[f'{self.lingua}/{f}']); ls.append(lng[self.lingua])
        return np.array([ids], dtype=np.int64), np.array([ls], dtype=np.int64)

    def render(self, silabas, modo='fala', passos=20, genero=0.0, vel=1.0, cabeca=0.35, cauda=0.3, vibrato=0.25, semente=1):
        """→ (áudio mono float32, t0): o áudio começa em t0 segundos (= início da 1ª sílaba − cabeca)."""
        sil = sorted(silabas, key=lambda s: s[0]); T0 = sil[0][0] - cabeca
        # palavras à moda do OpenUtau: cada uma começa na vogal e leva as consoantes de ataque da sílaba seguinte
        pal = [[['SP'], 0.0, None]]                       # [fonemas, início (s, relativo a T0), midi]
        vog = []                                          # (início, fim, midi) de cada vogal, pra curva de altura
        for i, (t, d, m, txt) in enumerate(sil):
            fs = txt.split(); k = next((j for j, f in enumerate(fs) if f in VOGAIS), 0)
            pal[-1][0] += fs[:k]
            fim = t + d; prox = sil[i + 1][0] if i + 1 < len(sil) else None
            if prox is not None and prox - fim < 0.04: fim = prox
            pal.append([fs[k:], t - T0, m]); vog.append((t - T0, fim - T0, m))
            if prox is None or prox - fim >= 0.04: pal.append([['SP'], fim - T0, None])
        fim_total = vog[-1][1] + cauda
        ini = [int(round(p[1] * QPS)) for p in pal] + [int(round(fim_total * QPS))]
        for i in range(1, len(ini)): ini[i] = max(ini[i], ini[i - 1] + 1)
        w_dur = np.diff(ini); F = int(ini[-1])
        fones = [f for p in pal for f in p[0]]; w_div = [len(p[0]) for p in pal]
        m_ref = [p[2] for p in pal]
        for i in range(len(m_ref)):                       # o silêncio herda a altura do vizinho
            if m_ref[i] is None: m_ref[i] = next((x for x in m_ref[i + 1:] + m_ref[:i][::-1] if x is not None), 57)
        m_int = [int(round(np.mean(m))) for m in m_ref]
        ph_midi = np.array([[m for m, p in zip(m_int, pal) for _ in p[0]]], dtype=np.int64)
        # 1) duração de cada fonema
        tk, lg = self._ids(fones, self.fon_d, self.lng_d)
        enc, mask = self.s_ling.run(None, {'tokens': tk, 'languages': lg, 'word_div': np.array([w_div], dtype=np.int64),
                                           'word_dur': np.array([w_dur], dtype=np.int64)})
        prev = self.s_dur.run(None, {'encoder_out': enc, 'x_masks': mask, 'ph_midi': ph_midi,
                                     'spk_embed': np.tile(self.emb_d, (1, len(fones), 1)).astype(np.float32)})[0][0]
        prev = np.maximum(prev, 1.0); dur = np.zeros(len(fones), dtype=np.int64); a = 0
        for n, wd, i0 in zip(w_div, w_dur, ini):          # dentro de cada palavra, escala pra caber exato
            pr = prev[a:a + n]; cortes = i0 + np.round(np.cumsum(pr) / pr.sum() * wd).astype(np.int64)
            cortes = np.maximum.accumulate(np.maximum(cortes, i0 + np.arange(1, n + 1))); cortes[-1] = i0 + wd
            dur[a:a + n] = np.diff(np.concatenate([[i0], cortes])); a += n
        dur = np.maximum(dur, 1); F = int(dur.sum())
        # 2) a curva de altura
        q = np.arange(F) / QPS; xs, ys = [], []
        for t0, t1, m in vog:
            if isinstance(m, (tuple, list)): xs += [t0 + 0.15 * (t1 - t0), t0 + 0.85 * (t1 - t0)]; ys += [m[0], m[-1]]
            elif modo == 'canto': xs += [t0 - 0.02, t1 - 0.05]; ys += [m, m]
            else: xs += [t0 + 0.4 * (t1 - t0)]; ys += [m]
        o = np.argsort(xs); curva = np.interp(q, np.array(xs)[o], np.array(ys, dtype=float)[o])
        rng = np.random.default_rng(semente)
        if modo == 'canto':
            for t0, t1, m in vog:                         # vibrato só nas notas longas, entrando devagar
                if t1 - t0 > 0.5:
                    s = (q >= t0) & (q < t1); tt = q[s] - t0
                    curva[s] += vibrato * np.minimum(1, np.clip(tt - 0.25, 0, None) / 0.3) * np.sin(2 * np.pi * 5.5 * tt)
        k = np.ones(7) / 7; curva = np.convolve(np.pad(curva, 3, mode='edge'), k, mode='valid')
        deriva = np.convolve(rng.standard_normal(F + 40), np.ones(41) / 41, mode='valid')[:F] * (1.2 if modo == 'fala' else 0.5)
        f0 = (440.0 * 2 ** ((curva + deriva - 69) / 12)).astype(np.float32)[None]
        # 3) acústico + vocoder
        tk, lg = self._ids(fones, self.fon, self.lng)
        mel = self.s_ac.run(None, {'tokens': tk, 'languages': lg, 'durations': dur[None], 'f0': f0,
                                   'gender': np.full((1, F), genero, dtype=np.float32),
                                   'velocity': np.full((1, F), vel, dtype=np.float32),
                                   'spk_embed': np.tile(self.emb, (1, F, 1)).astype(np.float32),
                                   'steps': np.array(passos, dtype=np.int64)})[0]
        onda = self.s_voc.run(None, {'mel': mel, 'f0': f0})[0][0]
        self.ultimo = dict(fones=fones, dur=dur, f0=f0[0])
        return onda.astype(np.float32), T0


def frase(t0, itens, passo=0.17):
    """monta sílabas em sequência: itens = [("fonemas", altura[, duração em passos])]; '-' = pausa (duração em passos)."""
    out = []; t = t0
    for it in itens:
        if it[0] == '-': t += passo * it[1]; continue
        d = passo * (it[2] if len(it) > 2 else 1.0)
        out.append((t, d, it[1], it[0])); t += d
    return out
