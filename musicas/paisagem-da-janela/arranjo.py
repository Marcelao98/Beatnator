"""Paisagem da Janela (Lô Borges / Fernando Brant, Clube da Esquina, 1972) como SYNTHWAVE, com a voz do Lô da
gravação. A banda anda a 110 bpm firme com suingue: cada batida divide em três (medido: ataque forte no 3º terço,
0,41, contra 0,17 no meio), então o baixo em colcheias e o arpejo da pista suingam junto (tercina). Bumbo no 1 e 3,
caixa com gate no 2 e 4. Saem o baixo e a bateria da banda nos grooves. A pista segue a gravação 1:1.
Acordes: partitura alinhada + som (Dó maior: C Em F Fm, G Am na ponte). Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4); P.tercina = True
P.secoes = [
    dict(nome='intro', cap='A banda', a=0, b=16),
    dict(nome='intro2', cap='A pista chega', a=16, b=32, kit='synthwave', v=1, banda='toda', vp=(0.4, 0.9)),
    dict(nome='verso1', cap='Verso 1', a=32, b=96, kit='synthwave', v=2, bate=0.6),
    dict(nome='ponte1', cap='Ponte', a=96, b=128, kit='synthwave', v=3, bate=1.0),
    dict(nome='verso2', cap='Verso 2', a=128, b=192, kit='synthwave', v=2),
    dict(nome='sobe', a=192, b=200, kit='synthwave', v=2, sobe=1, sil=1),
    dict(nome='cheio', cap='Pista cheia', a=200, b=256, kit='synthwave', v=3, bate=1.0),
    dict(nome='final', cap='Final com eco na voz', a=256, b=304, kit='synthwave', v=3, eco=0.8),
    dict(nome='saida', cap='Saída', a=304, b=316, kit='synthwave', v=1, banda='toda', vp=(0.7, 0.0)),
]
P.titulo = 'Paisagem da Janela (synthwave) — Clube da Esquina, 1972, com a voz do Lô Borges'
P.resumo = """A décima segunda faixa do Clube da Esquina como synthwave a 110 bpm, com o suingue da gravação. A pista segue
a gravação batida por batida; nada foi esticado."""
P.credito = """Música: "Paisagem da Janela" (Lô Borges e Fernando Brant), do álbum Clube da Esquina (Milton Nascimento e
Lô Borges, EMI-Odeon, 1972). Voz: Lô Borges (gravação original)."""
P.fazer(sys.argv[1])
