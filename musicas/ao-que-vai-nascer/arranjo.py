"""Ao Que Vai Nascer (Milton Nascimento / Fernando Brant, Clube da Esquina, 1972), a última faixa do disco, como
AMBIENTE que vira DOWNTEMPO, com a voz da gravação. Até 2:49 é voz, violão e orquestra, sem bateria e com o pulso
solto: a pista só sustenta quintas abertas (fundamental + quinta, sem terça) nos compassos em que a fundamental é
confiável (dados/quintas.json, de quintas.py) e se cala nos outros. De 1:38 a 2:05 o baixo da gravação entra e a pista
ganha sub e cordas. Em 2:49 a banda entra com bateria: a bateria divide cada batida da grade em TRÊS (ataques nos
terços, uns 4% adiantados), então a batida da pista vai nesses terços: bumbo em toda batida, palma nas ímpares,
chimbal nos três terços. Nenhuma nota nova no final (a harmonia dali não saiu confiável): a banda fica inteira.
A pista segue a gravação 1:1. Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import pista, sinte as S
from pista import Pista, em
Q = {int(k): v for k, v in json.load(open(AQUI / 'dados/quintas.json')).items()}
def kit_quintas(P, c):
    rz = Q.get(c.r)
    if rz is None or (Q.get(c.r - 4) == rz and c.i >= 4): return          # só no começo de cada trecho da mesma nota
    fim = c.r + 4
    while Q.get(fim) == rz and fim < c.s['b']: fim += 4
    dur = P.tb(min(fim, c.s['b'])) - c.t
    for m, v in ((em(rz, 46), 0.7), (em(rz, 46) + 7, 0.6), (em(rz, 46) + 12, 0.45)): P.ev('pad', c.t, S.nota_pad, m, dur, v, 1.2, 2.0)
    if c.v >= 2:
        P.ev('sub', c.t, pista.sub, em(rz, 28), dur * 0.97, 0.6)
        for q, m in enumerate((em(rz, 58), em(rz, 58) + 7)): P.ev('cordas', c.t, S.nota_arco, m, dur * 0.98, 0.6, pan=(q - 0.5) * 0.7)
def kit_tercos(P, c):
    par = c.r % 2 == 0; t0 = c.t - 0.04 * c.dt
    if c.v == 1:
        for q in range(3): P.ev('chimbal', t0 + q * c.dt / 3, S.chimbal, False, 0.25, pan=0.25)
        return
    P.kick(t0, 1.0 if par else 0.8, 'bumbod' if par else 'bumbo')
    if not par: P.ev('palma', t0, S.palma, 0.9); P.ev('caixa_gate', t0, pista.caixa_gate, 0.6)
    for q in range(3): P.ev('chimbal', t0 + q * c.dt / 3, S.chimbal, False, 0.3 + (0.2 if (3 * c.r + q) % 2 else 0), pan=0.25)
    P.ev('shaker', t0 + 2 * c.dt / 3, pista.shaker, 0.4, pan=-0.3)
pista.KITS.update(quintas=kit_quintas, tercos=kit_tercos); pista.SUBSTITUI.update(quintas=(), tercos=())
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='voz', cap='A voz e o violão', a=0, b=129, kit='quintas', v=1, vp=(0.0, 0.7)),
    dict(nome='desvio', cap='A harmonia sai de casa', a=129, b=161, kit='quintas', v=1, vp=0.7),
    dict(nome='baixo', cap='O baixo entra: sub e cordas', a=161, b=225, kit='quintas', v=2, vp=(0.7, 0.9)),
    dict(nome='volta', cap='De volta ao Si bemol', a=225, b=264, kit='quintas', v=1, vp=0.75),
    dict(nome='subida', cap='Subida', a=264, b=280, kit='quintas', v=1, sobe=2, vp=(0.75, 1.0), sil_banda=False),
    dict(nome='banda', cap='A banda entra: cai a batida', a=280, b=318, kit='tercos', v=3, bate=1.0, eco=0.6),
    dict(nome='saida', a=318, b=326, kit='tercos', v=1, vp=(0.7, 0.0)),
]
P.titulo = 'Ao Que Vai Nascer (ambiente e downtempo) — Clube da Esquina, 1972, com a voz do Milton'
P.resumo = """A faixa que fecha o Clube da Esquina. Milton canta solto por quase três minutos: ali a pista só sustenta
notas longas por baixo da voz, e se cala onde a harmonia da gravação não ficou clara. Quando a banda entra, a batida
cai junto, dividida em três como a bateria do disco. Nada foi esticado."""
P.credito = """Música: "Ao Que Vai Nascer" (Milton Nascimento e Fernando Brant), do álbum Clube da Esquina (Milton
Nascimento e Lô Borges, EMI-Odeon, 1972). Voz: Milton Nascimento (gravação original)."""
P.fazer(sys.argv[1])
