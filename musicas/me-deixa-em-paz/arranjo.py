"""Me Deixa em Paz (Monsueto / Ayrton Amorim, com Alaíde Costa e Milton; Clube da Esquina, 1972) como HOUSE DE VOZ,
com as vozes da gravação. A banda anda a 124–130 bpm. A harmonia desta é de samba-canção cheio de acordes de passagem
e NÃO saiu confiável do som (a partitura que havia também não casou: 19 de 85 compassos). Então a pista aqui não toca
nota nenhuma: só o chão do house (bumbo, chimbal aberto, palma, shaker, congas) — o kit 'ritmo'. Baixo, violão e
percussão da banda ficam inteiros. A palma vai nos tempos ímpares, onde a percussão da banda acentua.
O baixo da banda entra em R 160 (1:17): é ali que a pista fica cheia. A pista segue a gravação 1:1.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='percussao', cap='A percussão da banda', a=0, b=16),
    dict(nome='intro', cap='O bumbo chega', a=16, b=32, kit='ritmo', v=1, vp=(0.4, 0.9)),
    dict(nome='verso1', cap='Alaíde canta', a=32, b=128, kit='ritmo', v=2, bate=0.6),
    dict(nome='sobe1', cap='Subida', a=128, b=160, kit='ritmo', v=2, sobe=1, sil=1),
    dict(nome='baixo', cap='O baixo entra: pista cheia', a=160, b=240, kit='ritmo', v=3, bate=1.0),
    dict(nome='respiro', cap='Respiro', a=240, b=256, kit='ritmo', v=1, sobe=2, sil=1, vp=(0.5, 0.9)),
    dict(nome='volta', cap='A volta', a=256, b=304, kit='ritmo', v=3, bate=1.0),
    dict(nome='final', cap='Final com eco nas vozes', a=304, b=360, kit='ritmo', v=3, eco=0.8),
    dict(nome='saida', cap='Saída', a=360, b=379, kit='ritmo', v=1, vp=(0.7, 0.0)),
]
P.titulo = 'Me Deixa em Paz (house) — Clube da Esquina, 1972, com as vozes de Alaíde Costa e Milton Nascimento'
P.resumo = """A décima terceira faixa do Clube da Esquina com chão de house. A banda fica inteira e a pista só traz o ritmo:
bumbo, palma, chimbal e congas. A pista segue a gravação batida por batida; nada foi esticado."""
P.credito = """Música: "Me Deixa em Paz" (Monsueto e Ayrton Amorim), do álbum Clube da Esquina (Milton Nascimento e Lô
Borges, EMI-Odeon, 1972). Vozes: Alaíde Costa e Milton Nascimento (gravação original)."""
P.fazer(sys.argv[1])
