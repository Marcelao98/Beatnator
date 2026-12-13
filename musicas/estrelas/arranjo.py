"""Estrelas (Lô Borges / Márcio Borges, Clube da Esquina, 1972): a vinheta de 29 segundos como AMBIENTE, com a voz da
gravação. Não tem baixo, bateria nem pulso firme: a pista só põe um tapete de pad e sub nos acordes tirados do som
(Mi menor, Lá, Sol, Si menor) e uma subida no fim, que no álbum abre a porta pro Clube da Esquina nº 2.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='estrelas', cap='Estrelas', a=0, b=28, kit='ambiente', v=1, vp=(0.3, 0.8)),
    dict(nome='subida', cap='Subida pro Clube da Esquina nº 2', a=28, b=43, kit='ambiente', v=1, sobe=2, vp=(0.8, 1.0), sil_banda=False),
]
P.titulo = 'Estrelas (ambiente) — Clube da Esquina, 1972, com a voz original'
P.resumo = """A vinheta de 29 segundos do Clube da Esquina com um tapete de sintetizador por baixo e uma subida no fim,
que no álbum emenda no Clube da Esquina nº 2. Nada foi esticado."""
P.credito = """Música: "Estrelas" (Lô Borges e Márcio Borges), do álbum Clube da Esquina (Milton Nascimento e Lô Borges,
EMI-Odeon, 1972). Voz: gravação original."""
P.fazer(sys.argv[1])
