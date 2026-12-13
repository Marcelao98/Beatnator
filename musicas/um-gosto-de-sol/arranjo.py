"""Um Gosto de Sol (Milton Nascimento / Ronaldo Bastos, Clube da Esquina, 1972) como TRIP-HOP, par de Cais
(musicas/cais): mesmo tom (Dó menor), mesmo andamento (~97 bpm) e, no fim, a orquestra retoma o tema de Cais.
A gravação é só voz e piano, depois piano e orquestra: não tem baixo nem bateria, a pista é quem traz o chão.
A harmonia veio do som (sem partitura) e mistura maior e menor de um jeito que a medição não separa bem: por isso os
acordes da pista vão em QUINTAS ABERTAS (fundamental + quinta, sem terça), só nas fundamentais da escala de Dó menor.
Forma: voz e piano com tapete (R 3) → entra a batida quebrada (35) → respiro (131) → batida (163) → subida (211) →
a orquestra com o tema de Cais e a batida cheia (227) → saída (387). A pista segue a gravação 1:1.
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4); P.vinil_db = -42
ult = 0
for c in P.H['compassos']:
    r = c['raiz'] if c['raiz'] in (0, 2, 3, 5, 7, 8, 10) else ult; ult = r
    c['baixo'] = r; c['classes'] = [r, (r + 7) % 12, r, (r + 7) % 12]
P.secoes = [
    dict(nome='inicio', cap='Voz e piano', a=0, b=3),
    dict(nome='tapete', a=3, b=35, kit='triphop', v=1, vp=(0.2, 0.8)),
    dict(nome='batida1', cap='A batida entra', a=35, b=131, kit='triphop', v=2, bate=0.5),
    dict(nome='respiro', cap='Respiro', a=131, b=163, kit='triphop', v=1, vp=0.8),
    dict(nome='batida2', cap='A batida volta', a=163, b=211, kit='triphop', v=2),
    dict(nome='subida', cap='Subida', a=211, b=227, kit='triphop', v=1, sobe=2, vp=(0.6, 1.0), sil_banda=False),
    dict(nome='orquestra', cap='A orquestra e o tema de Cais: batida cheia', a=227, b=387, kit='triphop', v=3, bate=1.0, vg=1.2),
    dict(nome='saida', cap='Saída', a=387, b=410, kit='triphop', v=1, vp=(0.8, 0.0)),
]
P.titulo = 'Um Gosto de Sol (trip-hop) — Clube da Esquina, 1972, com a voz do Milton'
P.resumo = """A décima sexta faixa do Clube da Esquina como trip-hop, par de Cais: mesmo tom, mesmo andamento, e no fim a
orquestra do disco retoma o tema de Cais com a batida cheia por baixo. A pista segue a gravação batida por batida;
nada foi esticado."""
P.credito = """Música: "Um Gosto de Sol" (Milton Nascimento e Ronaldo Bastos), do álbum Clube da Esquina (Milton
Nascimento e Lô Borges, EMI-Odeon, 1972). Voz e orquestra: gravação original."""
P.fazer(sys.argv[1])
