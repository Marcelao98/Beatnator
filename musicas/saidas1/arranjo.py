"""Saídas e Bandeiras nº 1 (Milton Nascimento / Fernando Brant, Clube da Esquina, 1972) como BREAKBEAT em 5/4, com a
voz da gravação original. São 45 segundos: uma vinheta. A banda anda a ~137 bpm em compasso de CINCO (conferido: o Mi do
baixo cai a cada 5 batidas), então a bateria quebrada conta 3 + 2 (caixa no "2 e meio" e no 5). A pista segue a
gravação 1:1 (motor/pista.py). O baixo da banda fica (a linha Mi–Si–Sol é a assinatura da música); sai só a bateria.
A fita está meio semitom abaixo (−0,49): os synths descem junto. Pedal de Mi no grave.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=5, intro=10)
for c in P.H['compassos']: c['baixo'] = 4                      # pedal de Mi
BX = dict(bass=1.0)
P.secoes = [
    dict(nome='intro', cap='A pista sozinha, em cinco', a=-10, b=0, kit='breakbeat', v=1, sobe=1, vp=(0.7, 1.0)),
    dict(nome='levada', cap='A levada do violão', a=0, b=10, kit='breakbeat', v=2, banda=BX, bate=0.6),
    dict(nome='voz1', cap='A voz entra', a=10, b=30, kit='breakbeat', v=2, banda=BX),
    dict(nome='cheio1', cap='Bateria cheia', a=30, b=50, kit='breakbeat', v=3, banda=BX, bate=1.0),
    dict(nome='voz2', a=50, b=70, kit='breakbeat', v=3, banda=BX),
    dict(nome='cheio2', a=70, b=85, kit='breakbeat', v=3, banda=BX, eco=0.8),
    dict(nome='fim', cap='Fim', a=85, b=95, kit='breakbeat', v=1, banda='toda', vp=(0.8, 0.0)),
]
P.titulo = 'Saídas e Bandeiras nº 1 (breakbeat) — Clube da Esquina, 1972, com a voz original'
P.resumo = """A vinheta de 45 segundos do Clube da Esquina com bateria quebrada (breakbeat) em compasso de cinco tempos.
A pista segue a gravação batida por batida; nada foi esticado. O baixo, o violão e a voz são da gravação."""
P.credito = """Música: "Saídas e Bandeiras nº 1" (Milton Nascimento e Fernando Brant), do álbum Clube da Esquina
(Milton Nascimento e Lô Borges, EMI-Odeon, 1972). Voz: gravação original."""
P.fazer(sys.argv[1])
