"""San Vicente (Milton Nascimento / Fernando Brant, Clube da Esquina, 1972) como TRANCE DE HINO em compasso de três,
com a voz do Milton da gravação. A banda anda a ~148 bpm contando em TRÊS (medido: a bateria acentua a cada 3 batidas),
então o bumbo bate em todo tempo e a palma fecha cada compasso no 3. Começa quase à capela: ali só pad. A banda entra
aos poucos e cheia em R 216 (1:27): é o drop. A pista segue a gravação 1:1 (motor/pista.py). Acordes tirados do som
(tríades por compasso, Lá maior): a partitura que havia era de baixa confiança e ficou de fora. Fita +0,20 semitom.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=3)
P.secoes = [
    dict(nome='capela', cap='Quase à capela', a=0, b=60, kit='ambiente', v=1, vp=(0.0, 0.6)),
    dict(nome='coracao', cap='"Coração americano"', a=60, b=96, kit='ambiente', v=1, vp=0.75),
    dict(nome='chega', cap='O bumbo chega', a=96, b=120, kit='trance', v=1, banda='toda', sobe=1, vp=(0.5, 0.9)),
    dict(nome='verso', cap='Verso: groove em três', a=120, b=198, kit='trance', v=2, bate=0.6),
    dict(nome='sobe', cap='Subida', a=198, b=216, kit='trance', v=2, sobe=2, sil=1),
    dict(nome='drop', cap='A banda inteira: drop', a=216, b=312, kit='trance', v=3, bate=1.0),
    dict(nome='final', cap='Final', a=312, b=375, kit='trance', v=3, eco=0.8),
    dict(nome='saida', cap='Saída', a=375, b=390, kit='trance', v=1, banda='toda', vp=(0.7, 0.0)),
    dict(nome='fim', a=390, b=399),
]
P.titulo = 'San Vicente (trance) — Clube da Esquina, 1972, com a voz do Milton'
P.resumo = """A nona faixa do Clube da Esquina como trance de hino. A gravação conta em três, então o trance conta em três
também: bumbo em todo tempo, palma no terceiro. Milton começa quase sozinho; quando a banda entra inteira, cai o drop.
A pista segue a gravação batida por batida; nada foi esticado."""
P.credito = """Música: "San Vicente" (Milton Nascimento e Fernando Brant), do álbum Clube da Esquina (Milton Nascimento
e Lô Borges, EMI-Odeon, 1972). Voz: Milton Nascimento (gravação original)."""
P.fazer(sys.argv[1])
