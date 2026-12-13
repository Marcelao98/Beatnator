"""O Trem Azul (Lô Borges / Ronaldo Bastos, Clube da Esquina, 1972) como DEEP HOUSE melódico, com a voz do Lô da
gravação original. A banda anda a 129,2 bpm firme: a pista segue a gravação 1:1 (motor/pista.py), nada é esticado.
A gravação tem baixo e bateria: nos grooves eles saem (stems do demucs) e entram o bumbo 4/4, o baixo no contratempo e
os golpes de piano elétrico; nos respiros a banda volta inteira. A fita está 30 cents acima: os synths sobem junto.
Forma (R = batida da gravação; compasso = 4 batidas a partir de R 3): intro da banda (R 3–67, a pista entrando) →
verso 1 (67) → extensão D7–D♭7+ subindo (131) → refrão (143) → verso 2 (199) → extensão (259) → refrão 2 (275) →
solo de guitarra: respiro com a banda inteira e subida (331) → DROP no meio do solo (363) → refrão final com eco na
voz (395) → de novo (451) → a pista sai com o fade da gravação (491).
Uso: python arranjo.py <saida.wav>"""
import pathlib, sys
AQUI = pathlib.Path(__file__).parent; sys.path.insert(0, str(AQUI.parents[1] / 'motor'))
from pista import Pista
P = Pista(AQUI, compasso=4)
P.secoes = [
    dict(nome='entrada', cap='A banda', a=0, b=3),
    dict(nome='intro', a=3, b=35, kit='house', v=1, banda='toda', vp=(0.5, 0.7)),
    dict(nome='intro2', a=35, b=67, kit='house', v=1, banda='toda', sobe=1, vp=(0.7, 0.9)),
    dict(nome='verso1', cap='Verso 1: o groove entra', a=67, b=131, kit='house', v=2, bate=0.7),
    dict(nome='sobe1', cap='Subindo', a=131, b=143, kit='house', v=2, sobe=1, sil=1),
    dict(nome='refrao1', cap='Refrão', a=143, b=199, kit='house', v=3, bate=1.0),
    dict(nome='verso2', cap='Verso 2', a=199, b=259, kit='house', v=2, bate=0.5),
    dict(nome='sobe2', a=259, b=275, kit='house', v=2, sobe=1, sil=1),
    dict(nome='refrao2', cap='Refrão 2', a=275, b=331, kit='house', v=3, bate=1.0),
    dict(nome='solo', cap='Solo de guitarra: a banda inteira', a=331, b=363, kit='house', v=1, banda='toda', sobe=2, sil=1, bate=0.5, vp=(0.5, 0.9)),
    dict(nome='drop', cap='Drop no meio do solo', a=363, b=395, kit='house', v=3, bate=1.0, banda=dict(other=1.0)),
    dict(nome='refrao3', cap='Refrão final', a=395, b=451, kit='house', v=3, bate=0.8, eco=1.0),
    dict(nome='refrao4', a=451, b=491, kit='house', v=3, eco=1.0),
    dict(nome='saida', cap='Saída', a=491, b=509, kit='house', v=2, vp=(0.8, 0.2)),
]
P.titulo = 'O Trem Azul (deep house) — O Trem Azul (Clube da Esquina, 1972) com a voz do Lô Borges'
P.resumo = """A terceira faixa do Clube da Esquina repensada como deep house, com a voz do Lô Borges da gravação original.
A banda toca a 129 bpm firme, que já é andamento de house: a pista segue a gravação batida por batida e nada foi
esticado. Nos grooves saem o baixo e a bateria da banda e entram bumbo em todo tempo, baixo no contratempo e golpes de
piano elétrico; nos respiros a banda volta inteira. O drop cai no meio do solo de guitarra.
Acordes conferidos contra a gravação e sintetizados em Python; a voz, as guitarras e o órgão são da gravação."""
P.credito = """Música: "O Trem Azul" (Lô Borges e Ronaldo Bastos), do álbum Clube da Esquina (Milton Nascimento e
Lô Borges, EMI-Odeon, 1972). Voz: Lô Borges (gravação original)."""
P.fazer(sys.argv[1])
