"""Saídas e Bandeiras nº 2 (Milton Nascimento / Fernando Brant, Clube da Esquina, 1972) como BREAKBEAT em 5/4, a volta
mais PESADA da nº 1 (musicas/saidas1): mesma gravação de base, mas agora com 45 segundos de banda sozinha depois da
voz. Ali cai o drop: bateria quebrada cheia em cima da bateria e do baixo da banda, que ficam. Compasso de cinco
(3 + 2), pedal de Mi, fita −0,50. A pista segue a gravação 1:1. Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=5, intro=10)
for c in P.H['compassos']: c['baixo'] = 4
BX = dict(bass=1.0); TUDO = dict(bass=1.0, drums=1.0)
P.secoes = [
    dict(nome='intro', cap='A pista sozinha, em cinco', a=-10, b=0, kit='breakbeat', v=2, sobe=1, vp=(0.6, 1.0)),
    dict(nome='levada', cap='A levada', a=0, b=10, kit='breakbeat', v=2, banda=BX, bate=0.8),
    dict(nome='voz1', cap='A voz', a=10, b=50, kit='breakbeat', v=3, banda=BX, bate=0.6),
    dict(nome='voz2', a=50, b=85, kit='breakbeat', v=3, banda=BX, eco=0.8),
    dict(nome='sobe', cap='Subida', a=85, b=100, kit='breakbeat', v=2, banda='toda', sobe=2, sil=1),
    dict(nome='drop', cap='Drop: a banda e a pista juntas', a=100, b=175, kit='breakbeat', v=3, banda=TUDO, bate=1.0, vg=1.4),
    dict(nome='fim', cap='Fim', a=175, b=188, kit='breakbeat', v=1, banda='toda', vp=(0.8, 0.0)),
]
P.titulo = 'Saídas e Bandeiras nº 2 (breakbeat) — Clube da Esquina, 1972, com a voz original'
P.resumo = """A volta de Saídas e Bandeiras no Clube da Esquina, mais pesada: bateria quebrada em compasso de cinco e um
drop em cima da banda quando a voz sai. A pista segue a gravação batida por batida; nada foi esticado."""
P.credito = """Música: "Saídas e Bandeiras nº 2" (Milton Nascimento e Fernando Brant), do álbum Clube da Esquina (Milton
Nascimento e Lô Borges, EMI-Odeon, 1972). Voz: gravação original."""
P.fazer(sys.argv[1])
