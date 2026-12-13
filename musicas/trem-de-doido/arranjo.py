"""Trem de Doido (Lô Borges / Márcio Borges, Clube da Esquina, 1972) como PSYTRANCE, com a voz do Lô da gravação.
A banda já nasce a ~156 bpm (152–161), andamento de psytrance: a pista segue a gravação 1:1 (motor/pista.py).
Bumbo seco em toda batida, baixo em três semicolcheias entre os bumbos, linha ácida. Saem o baixo e a bateria da
banda nos grooves; a guitarra fica. Sem partitura: tríades tiradas do som, e a descida cromática do riff
(Em – D#m – D – C#m – C – G) saiu igual nas duas vezes em que aparece. Fita ~+0,45 semitom.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='banda', cap='A banda', a=0, b=16),
    dict(nome='intro', cap='A pista chega', a=16, b=52, kit='psy', v=1, banda='toda', sobe=1, sil=1, vp=(0.4, 0.9)),
    dict(nome='verso1', cap='Verso 1', a=52, b=140, kit='psy', v=2, bate=0.8),
    dict(nome='riff1', cap='A descida do riff: pista cheia', a=140, b=204, kit='psy', v=3, bate=1.0),
    dict(nome='verso2', cap='Verso 2', a=204, b=268, kit='psy', v=2),
    dict(nome='cheio2', cap='Pista cheia', a=268, b=396, kit='psy', v=3, bate=0.8),
    dict(nome='respiro', cap='Respiro e subida', a=396, b=412, kit='psy', v=1, banda='toda', sobe=2, sil=1, vp=(0.5, 0.9)),
    dict(nome='volta', cap='A volta', a=412, b=512, kit='psy', v=3, bate=1.0, eco=0.8),
    dict(nome='solo', cap='Final sem voz: a guitarra', a=512, b=576, kit='psy', v=3, vg=1.2),
    dict(nome='saida', cap='Saída', a=576, b=590, kit='psy', v=1, banda='toda', vp=(0.7, 0.0)),
]
P.titulo = 'Trem de Doido (psytrance) — Clube da Esquina, 1972, com a voz do Lô Borges'
P.resumo = """A décima nona faixa do Clube da Esquina como psytrance. A banda já toca a 156 bpm: a pista só precisou entrar
no trem. Segue a gravação batida por batida; nada foi esticado."""
P.credito = """Música: "Trem de Doido" (Lô Borges e Márcio Borges), do álbum Clube da Esquina (Milton Nascimento e Lô
Borges, EMI-Odeon, 1972). Voz: Lô Borges (gravação original)."""
P.fazer(sys.argv[1])
