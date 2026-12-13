"""Os Povos (Milton Nascimento / Márcio Borges, Clube da Esquina, 1972) como TECHNO MELÓDICO escuro, com a voz do
Milton da gravação. A banda conta em SEIS (o desenho do baixo repete a cada 6 batidas; aqui em meios compassos de 3,
começando em R 1) e o andamento respira de 111 a 126 bpm: a pista segue a gravação 1:1 (motor/pista.py).
Bumbo fundo em toda batida, sub rolando, arpejo lento, pad escuro. Saem o baixo e a bateria da banda nos grooves.
Em R 289–337 (2:28–2:52) a banda fica sem bateria: é a quebra, com subida. O fim (R 457+) é só voz e teclado: a
pista vira tapete e some. Sem partitura: tríades tiradas do som (Ré maior / Mi menor). Fita +0,20.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=3)
P.secoes = [
    dict(nome='inicio', cap='A banda', a=0, b=1),
    dict(nome='intro', a=1, b=37, kit='techno', v=1, banda='toda', vp=(0.2, 0.9)),
    dict(nome='verso1', cap='Verso 1', a=37, b=73, kit='techno', v=2, bate=0.6),
    dict(nome='escuro1', cap='Mi menor: pista cheia', a=73, b=133, kit='techno', v=3, bate=1.0),
    dict(nome='verso2', cap='Verso 2', a=133, b=193, kit='techno', v=2),
    dict(nome='escuro2', cap='Pista cheia', a=193, b=289, kit='techno', v=3, bate=0.8),
    dict(nome='quebra', cap='Quebra: a banda sem bateria', a=289, b=337, kit='techno', v=1, banda='toda', sobe=2, sil=1, vp=(0.4, 0.9)),
    dict(nome='volta', cap='A volta', a=337, b=385, kit='techno', v=3, bate=1.0),
    dict(nome='final', cap='Final', a=385, b=457, kit='techno', v=3, eco=0.8),
    dict(nome='saida', cap='Só voz e teclado', a=457, b=523, kit='ambiente', v=1, vp=(0.8, 0.0)),
]
P.titulo = 'Os Povos (techno melódico) — Clube da Esquina, 1972, com a voz do Milton'
P.resumo = """A décima quarta faixa do Clube da Esquina como techno melódico escuro. A gravação conta em seis e respira no
andamento; a pista segue batida por batida e nada foi esticado."""
P.credito = """Música: "Os Povos" (Milton Nascimento e Márcio Borges), do álbum Clube da Esquina (Milton Nascimento e Lô
Borges, EMI-Odeon, 1972). Voz: Milton Nascimento (gravação original)."""
P.fazer(sys.argv[1])
