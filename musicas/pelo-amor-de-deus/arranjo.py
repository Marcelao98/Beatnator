"""Pelo Amor de Deus (Milton Nascimento / Fernando Brant, Clube da Esquina, 1972) como ACID HOUSE, com a voz do
Milton da gravação. É a faixa mais torta do disco: 112 → 118 bpm, baixo de blues em Lá com notas de passagem (Mi
bemol, Si bemol), e a harmonia NÃO saiu confiável do som. Então a pista não toca acorde nenhum: é o chão do house
(kit 'ritmo') mais uma linha ácida (303) que só dobra, em oitavas, a nota do baixo da gravação batida por batida
(dados/baixo.json) — sem terça nem quinta, pra não inventar harmonia. A banda fica inteira.
No trecho sem voz (R 90–122, 0:50–1:07) a linha ácida abre o filtro: é o drop. A pista segue a gravação 1:1.
Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import pista, sinte as S
from pista import Pista, em
BX = {int(k): v for k, v in json.load(open(AQUI / 'dados/baixo.json')).items()}
def kit_acido(P, c):
    pista.kit_ritmo(P, c)
    if c.v == 1 or c.r not in BX: return
    rz = em(BX[c.r], 33); abre = c.s.get('abre', 0.4)
    for q, oit in enumerate((0, 0, 12, 0) if c.r % 2 == 0 else (0, 12, 0, 12)):
        P.ev('acid', c.t + q * c.dt / 4, S.nota_acid, rz + oit, c.dt / 4 * (0.9 if oit else 0.6), 0.85, oit == 12, 500 + 2800 * abre * (0.5 + 0.5 * c.fr))
pista.KITS['acido'] = kit_acido; pista.SUBSTITUI['acido'] = (); pista.ROLO += ('acido',)
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='inicio', cap='A voz e a percussão', a=0, b=2),
    dict(nome='intro', a=2, b=34, kit='acido', v=1, vp=(0.2, 0.9)),
    dict(nome='acido1', cap='O baixo entra: a linha ácida', a=34, b=66, kit='acido', v=2, bate=0.7, abre=0.3),
    dict(nome='cheio1', cap='Pista cheia', a=66, b=82, kit='acido', v=3, abre=0.5),
    dict(nome='sobe', a=82, b=90, kit='acido', v=2, sobe=1, sil=1, abre=0.7),
    dict(nome='drop', cap='Sem voz: a 303 abre', a=90, b=122, kit='acido', v=3, bate=1.0, abre=1.0, vg=1.2),
    dict(nome='volta', cap='A voz volta', a=122, b=154, kit='acido', v=2, abre=0.4),
    dict(nome='final', cap='Final', a=154, b=226, kit='acido', v=3, bate=0.8, eco=0.8, abre=0.8),
    dict(nome='fim', a=226, b=229),
]
P.titulo = 'Pelo Amor de Deus (acid house) — Clube da Esquina, 1972, com a voz do Milton'
P.resumo = """A décima sétima faixa do Clube da Esquina como acid house. A banda fica inteira; a pista traz o chão do house
e uma linha ácida que dobra o baixo da gravação. Segue a gravação batida por batida; nada foi esticado."""
P.credito = """Música: "Pelo Amor de Deus" (Milton Nascimento e Fernando Brant), do álbum Clube da Esquina (Milton
Nascimento e Lô Borges, EMI-Odeon, 1972). Voz: Milton Nascimento (gravação original)."""
P.fazer(sys.argv[1])
