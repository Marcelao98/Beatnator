"""Cravo e Canela (Milton Nascimento / Ronaldo Bastos, Clube da Esquina, 1972) como HOUSE TRIBAL, com a voz da
gravação original. A banda anda a ~120 bpm (115–122, respira) em compasso de TRÊS batidas (medido: o acento volta a
cada 3), divisão em dois. O bumbo bate em todo tempo, a palma fecha cada compasso no 3, e as congas da pista conversam
com a percussão da banda, que FICA (só o baixo é trocado). A pista segue a gravação 1:1 (motor/pista.py).
Sem partitura lida: os acordes saíram do som (tríades por compasso). Fita +0,25 semitom.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=3)
P.secoes = [
    dict(nome='percussao', cap='A percussão da banda', a=0, b=18),
    dict(nome='intro', cap='O bumbo chega', a=18, b=36, kit='tribal', v=1, banda='toda', vp=(0.5, 0.9)),
    dict(nome='verso1', cap='Verso 1', a=36, b=60, kit='tribal', v=2, bate=0.6),
    dict(nome='refrao1', cap='Refrão', a=60, b=84, kit='tribal', v=3, bate=1.0),
    dict(nome='verso2', cap='Verso 2', a=84, b=108, kit='tribal', v=2),
    dict(nome='refrao2', cap='Refrão 2', a=108, b=132, kit='tribal', v=3, bate=0.8),
    dict(nome='quebra', cap='Quebra: só a banda, subindo', a=132, b=165, kit='tribal', v=1, banda='toda', sobe=2, sil=1, vp=(0.4, 0.9)),
    dict(nome='verso3', cap='A volta', a=165, b=192, kit='tribal', v=3, bate=1.0),
    dict(nome='final', cap='Refrão final', a=192, b=240, kit='tribal', v=3, bate=0.8),
    dict(nome='final2', a=240, b=279, kit='tribal', v=3, eco=0.8),
    dict(nome='saida', cap='Saída', a=279, b=289, kit='tribal', v=1, banda='toda', vp=(0.7, 0.0)),
]
P.titulo = 'Cravo e Canela (house tribal) — Clube da Esquina, 1972, com a voz original'
P.resumo = """A sexta faixa do Clube da Esquina como house tribal. A gravação conta em três, então o bumbo e a palma contam
em três também. A percussão da banda fica e as congas da pista conversam com ela. A pista segue a gravação batida por
batida; nada foi esticado."""
P.credito = """Música: "Cravo e Canela" (Milton Nascimento e Ronaldo Bastos), do álbum Clube da Esquina (Milton
Nascimento e Lô Borges, EMI-Odeon, 1972). Voz: gravação original."""
P.fazer(sys.argv[1])
