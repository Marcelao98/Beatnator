"""Lilia (Milton Nascimento, Clube da Esquina, 1972) como DRUM AND BASS, com o vocalise do Milton da gravação.
A banda anda a 88 bpm firme, que dobra exato pra 176: a bateria da pista toca DOIS compassos pra cada compasso da
gravação (bumbo no 1, caixa no 2 e no 4 do tempo dobrado), com baixo reese em nota longa. A voz fica no tempo dela,
flutuando em cima. Saem o baixo e a bateria da banda nos grooves. O baixo da banda entra em R 51 (0:36): ali a pista
fica cheia. A pista segue a gravação 1:1. Acordes: partitura alinhada + som (Em, Am7(9), Dm7(9), Gadd9, C).
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='inicio', cap='A banda', a=0, b=3),
    dict(nome='intro', a=3, b=19, kit='dnb', v=1, banda='toda', vp=(0.3, 0.9)),
    dict(nome='voz', cap='A bateria dobrada entra', a=19, b=51, kit='dnb', v=2, bate=0.6),
    dict(nome='cheio', cap='O baixo entra: pista cheia', a=51, b=115, kit='dnb', v=3, bate=1.0),
    dict(nome='respiro', cap='Respiro e subida', a=115, b=131, kit='dnb', v=1, banda='toda', sobe=2, sil=1, vp=(0.5, 0.9)),
    dict(nome='volta', cap='A volta', a=131, b=195, kit='dnb', v=3, bate=1.0, eco=0.8),
    dict(nome='saida', cap='Saída', a=195, b=208, kit='dnb', v=1, banda='toda', vp=(0.7, 0.0)),
]
P.titulo = 'Lilia (drum and bass) — Clube da Esquina, 1972, com a voz do Milton'
P.resumo = """A décima oitava faixa do Clube da Esquina como drum and bass. A gravação anda a 88 bpm, que dobra exato pra
176: a bateria corre no dobro enquanto a voz do Milton fica no tempo dela. A pista segue a gravação batida por batida;
nada foi esticado."""
P.credito = """Música: "Lilia" (Milton Nascimento), do álbum Clube da Esquina (Milton Nascimento e Lô Borges, EMI-Odeon,
1972). Voz: Milton Nascimento (gravação original)."""
P.fazer(sys.argv[1])
