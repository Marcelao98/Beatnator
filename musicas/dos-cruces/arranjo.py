"""Dos Cruces (Carmelo Larrea, na voz do Milton; Clube da Esquina, 1972) como DOWNTEMPO, com a voz da gravação.
É um bolero cantado SOLTO: até 3:20 não há baixo nem bateria e o pulso respira demais pra uma batida eletrônica
seguir sem atropelar a voz. Então a pista respeita: nesse trecho só um bordão (pedal de Lá + Mi, quinta aberta, que
serve tanto pra parte em Lá menor quanto pra em Lá maior) e a sala. Quando a banda entra (R 370, 3:20) com o vamp
Lá–Sol–Lá–Mi, aí sim cai a batida: bumbo nos tempos pares, caixa larga nos ímpares (onde a bateria da banda acentua),
pad e cordas em quintas abertas seguindo a nota do baixo da gravação batida por batida (dados/baixo.json).
A banda fica inteira (nada é tirado). A pista segue a gravação 1:1. Uso: python arranjo.py <saida.wav>"""
import json, pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
import pista, sinte as S
from pista import Pista, em
BX = {int(k): v for k, v in json.load(open(AQUI / 'dados/baixo.json')).items()}
def kit_bordao(P, c):
    if c.j == 0:
        for m, v in ((45, 0.7), (52, 0.6), (57, 0.5), (64, 0.3)): P.ev('pad', c.t, S.nota_pad, m, c.prox * 1.3, v, 1.5, 2.5)
        P.ev('sub', c.t, pista.sub, 33, c.prox * 0.98, 0.5)
def kit_bolero(P, c):
    rz = BX.get(c.r, 9); muda = BX.get(c.r - 1) != rz; par = c.r % 2 == 0
    dur = next((k for k in range(1, 9) if BX.get(c.r + k, rz) != rz), 8) * c.dt
    if par: P.kick(c.t, 1.0 if c.v == 3 else 0.85, 'bumbod' if c.v == 3 else 'bumbo')
    else: P.ev('caixa_gate', c.t, pista.caixa_gate, 0.9 if c.v == 3 else 0.7); P.ev('palma', c.t, S.palma, 0.5)
    P.ev('chimbal', c.t, S.chimbal, False, 0.35, pan=0.25); P.ev('chimbal', c.t + c.dt / 2, S.chimbal, False, 0.25, pan=0.25)
    if c.v == 3: P.ev('shaker', c.t + c.dt / 4, pista.shaker, 0.3, pan=-0.3); P.ev('shaker', c.t + 3 * c.dt / 4, pista.shaker, 0.4, pan=-0.3)
    if muda or c.i == 0:                                         # quintas abertas na nota do baixo: sem terça, não briga com a banda
        for m, v in ((em(rz, 45), 0.7), (em(rz, 45) + 7, 0.6), (em(rz, 45) + 12, 0.5)): P.ev('pad', c.t, S.nota_pad, m, dur, v, 0.15, 0.8)
        if c.v == 3:
            for q, m in enumerate((em(rz, 57), em(rz, 57) + 7, em(rz, 57) + 12)): P.ev('cordas', c.t, S.nota_arco, m, dur * 0.98, 0.7, pan=(q - 1) * 0.5)
    if c.v == 3: P.ev('arp', c.t + c.dt / 2, S.nota_pluck, em(rz, 69) + (7 if c.r % 4 >= 2 else 0), 0.45, 0.3, pan=0.3 if par else -0.3)
pista.KITS.update(bordao=kit_bordao, bolero=kit_bolero); pista.SUBSTITUI.update(bordao=(), bolero=())
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='parte1', cap='Parte 1: a voz e o bordão', a=0, b=132, kit='bordao', v=1, vp=(0.0, 0.6)),
    dict(nome='parte1b', cap='A voz cresce', a=132, b=256, kit='bordao', v=1, vp=0.75),
    dict(nome='violoes', cap='Os violões', a=256, b=280, kit='bordao', v=1, vp=0.6),
    dict(nome='parte2', cap='Parte 2', a=280, b=352, kit='bordao', v=1, vp=0.75),
    dict(nome='subida', cap='Subida', a=352, b=370, kit='bordao', v=1, sobe=2, vp=(0.75, 1.0), sil_banda=False),
    dict(nome='banda', cap='A banda entra: cai a batida', a=370, b=398, kit='bolero', v=2, bate=0.8),
    dict(nome='cheio', cap='Batida cheia', a=398, b=488, kit='bolero', v=3, bate=1.0),
    dict(nome='respiro', a=488, b=502, kit='bolero', v=2),
    dict(nome='final', cap='Final', a=502, b=572, kit='bolero', v=3, bate=0.8, eco=0.8),
    dict(nome='saida', a=572, b=579, kit='bordao', v=1, vp=(0.6, 0.0)),
]
P.titulo = 'Dos Cruces (downtempo) — Clube da Esquina, 1972, com a voz do Milton'
P.resumo = """O bolero do Clube da Esquina como downtempo. Milton canta solto, sem pulso fixo, por mais de três minutos: ali
a pista só sustenta um bordão de Lá e Mi por baixo da voz. Quando a banda entra, a batida cai junto e segue a gravação
batida por batida. Nada foi esticado."""
P.credito = """Música: "Dos Cruces" (Carmelo Larrea), do álbum Clube da Esquina (Milton Nascimento e Lô Borges,
EMI-Odeon, 1972). Voz: Milton Nascimento (gravação original)."""
P.fazer(sys.argv[1])
