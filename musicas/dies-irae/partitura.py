"""Leitura do Dies irae (Verdi) para o arranjo: a partes.json conferida no Retronator (coro SATB + redução de piano,
91 compassos 4/4) vira linhas de voz, escalas, trêmulos expandidos, acordes-martelo e a harmonia por meio compasso.
`python partitura.py` imprime a harmonia de cada compasso para conferir."""
import json, pathlib
from collections import defaultdict

AQUI = pathlib.Path(__file__).parent
D = json.load(open(AQUI / 'dados/partes.json'))
P = {p['nome']: p['notas'] for p in D['pautas']}
NOMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
nm = lambda m: NOMES[m % 12] + str(m // 12 - 1)


def linha(nome, sem_pedal=False):
    """notas (compasso, tempo, dur, midi) de uma voz, com as ligaduras juntadas.
    sem_pedal: tira a nota de 4 tempos que fica parada embaixo da linha que anda (o G dos c. 5–8)"""
    ns = sorted(P[nome], key=lambda e: (e[0], e[1], -e[2]))
    if sem_pedal:
        ns = [e for e in ns if not (e[2] >= 4 and any(o[0] == e[0] and o[2] < 4 for o in ns))]
    out = []
    for n, t, d, ms, liga, ex in ns:
        for m in ms:
            ab = [i for i, o in enumerate(out) if o[4] and o[3] == m and abs(o[0] * 4 + o[1] + o[2] - (n * 4 + t)) < 1e-3]
            if ab:
                i = ab[0]; out[i] = (out[i][0], out[i][1], out[i][2] + d, m, liga); continue
            out.append((n, t, d, m, liga))
    return sorted(x[:4] for x in out)


CORO = {v: linha(v) for v in ('Soprano', 'Alto', 'Tenor', 'Bass')}
TEMA = linha('Soprano', sem_pedal=True)          # a melodia que anda (o "Dies irae" descendo), sem o Sol parado


def rapidas(n):
    """escalas e arpejos das cordas no compasso n (notas de até 1/2 tempo, sem trêmulo): (tempo, dur, midi de cima)"""
    return [(t, d, max(ms)) for c, t, d, ms, l, ex in P['Piano D'] if c == n and d <= 0.5 + 1e-6 and not ex.get('trem')]


def tremulos(n, maos=('Piano D', 'Piano E')):
    """trêmulos e notas longas do piano (as cordas): trêmulo expandido em semicolcheias (ou colcheias se 1 barra),
    alternando com a nota 'alt' quando é trêmulo de par.  -> (tempo, dur, midi)"""
    out = []
    for mao in maos:
        for c, t, d, ms, l, ex in P[mao]:
            if c != n: continue
            if ex.get('trem'):
                passo = 0.5 if ex['trem'] == 1 else 0.25
                alt = ex.get('alt') or ms
                k = 0
                while k * passo < d - 1e-6:
                    for m in (ms if k % 2 == 0 else alt): out.append((t + k * passo, passo, m))
                    k += 1
            elif d >= 1 - 1e-6 and len(ms) <= 2:
                for m in ms: out.append((t, d, m))
    return out


def martelos(n):
    """acordes-martelo do compasso: [(tempo, [midi])] onde a mão direita bate acorde de 3+ notas (ou a esquerda,
    oitava grave sozinha, nos c. 11–12) e nada corre entre eles"""
    acs = defaultdict(set)
    for mao in ('Piano D', 'Piano E'):
        for c, t, d, ms, l, ex in P[mao]:
            if c == n and d >= 1 - 1e-6 and not ex.get('trem') and (len(ms) >= 3 or (mao == 'Piano E' and len(ms) >= 2)):
                acs[round(t, 3)].update(ms)
    if rapidas(n): return []
    return sorted((t, sorted(ms)) for t, ms in acs.items())


def e_martelo(n):
    """compasso de martelos 'do Verdi' (acorde no 1 e no 3): leva a gran cassa nos contratempos 2 e 4"""
    rh = sorted({round(t, 3) for c, t, d, ms, l, ex in P['Piano D'] if c == n})
    return rh == [0.0, 2.0] and bool(martelos(n))


# ---------------------------------------------------------------- harmonia por meio compasso
def _peso(n, t0, t1):
    """classes de altura pesadas pela duração que soam em [t0, t1) do compasso n (sem as escalas rápidas)"""
    w = defaultdict(float); grave = defaultdict(float)
    for nome, notas in P.items():
        for c, t, d, ms, l, ex in notas:
            if c != n or (d <= 0.5 + 1e-6 and nome.startswith('Piano') and not ex.get('trem')) and len(ms) < 3: continue
            ov = max(0.0, min(t + d, t1) - max(t, t0))
            if ov <= 0: continue
            for m in ms + (ex.get('alt') or []):
                w[m % 12] += ov * (0.5 if ex.get('alt') else 1)
            if nome in ('Bass', 'Piano E'): grave[min(ms) % 12] += ov
    return w, grave


# trechos onde a harmonia lida não serve de pad (linha cromática em uníssono): o acorde é escrito à mão, conferido
# com a partitura (c. 3–4: Sol menor e Mi bemol; c. 4 é a escala cromática do baixo subindo pra Sol)
MAO = {(3, 0): ([7, 10, 2], 7), (3, 1): ([3, 7, 10], 3), (4, 0): ([4, 7, 10], 4), (4, 1): ([2, 6, 9], 2)}
HARM = {}
for n in range(1, 92):
    for h in (0, 1):
        if (n, h) in MAO:
            HARM[(n, h)] = MAO[(n, h)]; continue
        w, g = _peso(n, h * 2, h * 2 + 2)
        if not w:
            HARM[(n, h)] = HARM.get((n, 0) if h else (n - 1, 1), ([7, 10, 2], 7)); continue
        mx = max(w.values())
        pcs = [pc for pc, v in sorted(w.items(), key=lambda kv: -kv[1]) if v >= 0.3 * mx][:4]
        baixo = max(g, key=g.get) if g else pcs[0]
        HARM[(n, h)] = (pcs, baixo)


def voicing(pcs, base=55):
    """acorde fechado a partir de Sol 3 (pad)"""
    return sorted(base + ((pc - base) % 12) for pc in pcs)


if __name__ == '__main__':
    for n in range(1, 92):
        print(f'{n:3d}', ' | '.join(f"{'+'.join(NOMES[p] for p in HARM[(n, h)][0]):16s} baixo {NOMES[HARM[(n, h)][1]]:3s}" for h in (0, 1)),
              ' martelo' if e_martelo(n) else '', f' rápidas {len(rapidas(n))}' if rapidas(n) else '')
    print('tema:', ' '.join(f'{c}:{t:g}:{nm(m)}:{d:g}' for c, t, d, m in TEMA if c <= 8))
