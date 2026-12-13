"""Nuvem Cigana (Lô Borges / Ronaldo Bastos, Clube da Esquina, 1972) como HOUSE SOLAR com suingue de tercina, com a
voz da gravação original. A banda anda a 120 bpm firme em 12/8: cada batida se divide em TRÊS (medido com
motor/subdivisao.py), então o chimbal e o baixo do house caem no terceiro terço da batida (shuffle), não no meio.
A gravação quase não tem bateria: a pista é quem traz o chão. A pista segue a gravação 1:1 (motor/pista.py).
Fita +0,21 semitom. Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4); P.tercina = True
P.secoes = [
    dict(nome='violao', cap='O violão sozinho', a=0, b=16),
    dict(nome='intro', cap='A pista chega', a=16, b=32, kit='house', v=1, banda='toda', vp=(0.4, 0.8)),
    dict(nome='verso1', cap='Verso 1', a=32, b=88, kit='house', v=2, bate=0.6),
    dict(nome='sobe1', a=88, b=96, kit='house', v=2, sobe=1, sil=1),
    dict(nome='verso2', cap='Verso 2: pista cheia', a=96, b=176, kit='house', v=3, bate=1.0),
    dict(nome='ponte', cap='Ponte: respiro', a=176, b=208, kit='house', v=1, banda='toda', sobe=2, sil=1, vp=(0.5, 0.9)),
    dict(nome='volta', cap='A volta', a=208, b=272, kit='house', v=3, bate=1.0),
    dict(nome='final', cap='Final com eco na voz', a=272, b=328, kit='house', v=3, eco=1.0),
    dict(nome='saida', cap='Saída', a=328, b=340, kit='house', v=1, banda='toda', vp=(0.7, 0.0)),
]
P.titulo = 'Nuvem Cigana (house) — Clube da Esquina, 1972, com a voz original'
P.resumo = """A quinta faixa do Clube da Esquina como house solar a 120 bpm. A gravação anda em 12/8 (cada batida dividida
em três), então o house ganhou suingue de tercina pra andar junto. A pista segue a gravação batida por batida; nada
foi esticado. Voz e violões são da gravação."""
P.credito = """Música: "Nuvem Cigana" (Lô Borges e Ronaldo Bastos), do álbum Clube da Esquina (Milton Nascimento e
Lô Borges, EMI-Odeon, 1972). Voz: gravação original."""
P.fazer(sys.argv[1])
