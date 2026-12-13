"""Nada Será Como Antes (Milton Nascimento / Ronaldo Bastos, Clube da Esquina, 1972) como PROGRESSIVE HOUSE, com a voz
da gravação. A banda anda a 125–132 bpm: a pista segue a gravação 1:1 (motor/pista.py). Saem o baixo e a bateria da
banda nos grooves. O trecho sem voz (R 211–271, 1:39–2:07) é o drop. Acordes: partitura alinhada + som (Ré menor).
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='inicio', cap='A banda', a=0, b=3),
    dict(nome='intro', a=3, b=35, kit='house', v=1, banda='toda', vp=(0.4, 0.9)),
    dict(nome='verso1', cap='O groove entra', a=35, b=115, kit='house', v=2, bate=0.7),
    dict(nome='cheio1', cap='Pista cheia', a=115, b=195, kit='house', v=3, bate=1.0),
    dict(nome='respiro', cap='Respiro e subida', a=195, b=211, kit='house', v=1, banda='toda', sobe=2, sil=1, vp=(0.5, 0.9)),
    dict(nome='drop', cap='Drop sem voz', a=211, b=271, kit='house', v=3, bate=1.0, vg=1.2),
    dict(nome='volta', cap='A voz volta', a=271, b=303, kit='house', v=2),
    dict(nome='final', cap='Final', a=303, b=391, kit='house', v=3, bate=0.8, eco=0.8),
    dict(nome='saida', cap='Saída', a=391, b=423, kit='house', v=1, banda='toda', vp=(0.7, 0.0)),
]
P.titulo = 'Nada Será Como Antes (progressive house) — Clube da Esquina, 1972, com a voz original'
P.resumo = """A vigésima faixa do Clube da Esquina como progressive house. A pista segue a gravação batida por batida;
nada foi esticado."""
P.credito = """Música: "Nada Será Como Antes" (Milton Nascimento e Ronaldo Bastos), do álbum Clube da Esquina (Milton
Nascimento e Lô Borges, EMI-Odeon, 1972). Voz: gravação original."""
P.fazer(sys.argv[1])
