"""Um Girassol da Cor de Seu Cabelo (Lô Borges / Márcio Borges, Clube da Esquina, 1972) como VOCAL TRANCE, com a voz
da gravação original. A banda anda a 141 → 148 bpm (acelera sozinha): a pista segue a gravação 1:1 (motor/pista.py).
Forma: violão (R 0) → verso 1 (32) → refrão (96) → verso 2 (160) → refrão 2 (224) → a banda sai e fica a ORQUESTRA
sozinha (R 304–440, 2:08–3:03): ali a pista se cala inteira, porque as cordas tocam soltas, sem pulso pra seguir; só
no fim entra um pad com subida → a banda volta em R 440 e a pista cai junto, cheia, até o fim.
Fita +0,22 semitom. Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='violao', cap='O violão', a=0, b=16),
    dict(nome='intro', cap='A pista chega', a=16, b=32, kit='trance', v=1, banda='toda', sobe=1, vp=(0.4, 0.9)),
    dict(nome='verso1', cap='Verso 1', a=32, b=96, kit='trance', v=2, bate=0.6),
    dict(nome='refrao1', cap='Refrão', a=96, b=160, kit='trance', v=3, bate=1.0),
    dict(nome='verso2', cap='Verso 2', a=160, b=216, kit='trance', v=2),
    dict(nome='sobe2', a=216, b=224, kit='trance', v=2, sobe=1, sil=1),
    dict(nome='refrao2', cap='Refrão 2', a=224, b=288, kit='trance', v=3, bate=1.0),
    dict(nome='some', a=288, b=304, kit='trance', v=1, banda='toda', vp=(0.8, 0.0)),
    dict(nome='orquestra', cap='A orquestra sozinha', a=304, b=408),
    dict(nome='subida', cap='Subida', a=408, b=440, kit='ambiente', v=1, sobe=2, sil=1, vp=(0.3, 1.0)),
    dict(nome='final', cap='A banda volta: drop', a=440, b=544, kit='trance', v=3, bate=1.0, eco=0.8),
    dict(nome='final2', cap='Final sem voz', a=544, b=584, kit='trance', v=3),
    dict(nome='saida', a=584, b=599, kit='trance', v=1, banda='toda', vp=(0.7, 0.0)),
]
P.titulo = 'Um Girassol da Cor de Seu Cabelo (vocal trance) — Clube da Esquina, 1972, com a voz original'
P.resumo = """A oitava faixa do Clube da Esquina como vocal trance. A banda acelera sozinha de 141 pra 148 bpm e a pista
vai junto, batida por batida; nada foi esticado. No meio, a orquestra do disco toca sozinha, sem pista nenhuma, e a
volta da banda vira o drop."""
P.credito = """Música: "Um Girassol da Cor de Seu Cabelo" (Lô Borges e Márcio Borges), do álbum Clube da Esquina (Milton
Nascimento e Lô Borges, EMI-Odeon, 1972). Voz e orquestra: gravação original."""
P.fazer(sys.argv[1])
