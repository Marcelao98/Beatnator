# Beatnator (canal A Beat of Hope) — diário

Repositório **Beatnator** (canal **A Beat of Hope**), à parte do Retronator: música clássica em versão eletrônica. O nome brinca com o "A Bit of Hope"
(Umineko) do Retronator. Notas lidas e conferidas da partitura; os sons saem todos de síntese em Python (`motor/sinte.py`:
osciladores PolyBLEP, supersaw, coro com formantes, bateria sintetizada, sidechain, delay, reverb, master).

## 03/12/2026 — Lacrimosa – Eclipse (Mozart, K. 626), v1
- Pedido dele: "uma versão de música eletrônica do Mozart… tem que transmitir a mesma sensação da original". Minha
  recomendação, aceita: **melodic techno** (linha Afterlife/Tale Of Us/Anyma) — escuro e solene como a Lacrimosa, com o
  arco build-up/drop que ela já tem; trance puro ficaria eufórico demais, techno dark perderia a melodia.
  Nome da faixa (dele): **Lacrimosa – Eclipse**.
- Dados: `musicas/lacrimosa/dados/` = coro (PDF do Coro Laudate de Lisboa) + orquestra (redução de TheoA), cópia da
  leitura conferida da Lacrimega (Retronator, `acervo/mozart-lacrimosa/`).
- 122 bpm; a semínima pontuada do 12/8 = 2 tempos (meio tempo): compasso da partitura = 8 tempos (3,93 s), as colcheias
  dos suspiros caem em tercinas sobre o bumbo 4/4.
- Forma (`FORMA` no arranjo.py): intro (c. 1–2 ×2, só suspiros + pad) → entrada (bumbo, baixo rolante, chimbal, rumble)
  → Lacrimosa c. 3–8 (coro) → c. 9–14 (+ chimbal aberto) → pausa c. 15–19 ("Huic ergo / Pie Jesu", sem bateria) →
  subida c. 20–21 (rufo de caixa acelerando, riser, filtro do pad abrindo) → **drop c. 22–28** ("Dona eis requiem",
  + lead supersaw dobrando o soprano 8ª acima) → drop 2 c. 3–8 → Amen c. 29–30 sem bateria, reverb longo.
- Instrumentos: coro = serras com vibrato + formantes "aah"; suspiros = pluck com filtro + delay pingue-pongue de ¾ de
  tempo; pad = supersaw (acordes por semínima pontuada, das classes de altura soando no coro + redução); baixo =
  sub + serra, nas 3 semicolcheias entre os bumbos, nota = Baixo do coro (ou a redução quando ele pausa).
  Sidechain no pad, baixo, rumble, lead e (leve) coro; reverb de 5 s ("catedral") no coro, suspiros, pad e lead.
- Memória: a 1ª tentativa morreu sem memória (7 GB; faixas em float64); agora uma faixa por vez em float32 (~0,9 GB).
- Energia por seção (RMS): intro −19, entrada −13,6, Lacrimosa −12,4, c. 9–14 −12,0, pausa −15,3, subida −17,
  drop −11,9, drop 2 −11,8, Amen −18,2 dB; sem cortes.
- **v1**: `saida/lacrimosa-eclipse-v1.mp3` (2:54, −14 LUFS). `bash musicas/lacrimosa/fazer.sh v2` refaz.

## 03/12/2026 — v2: a Lacrimosa REPENSADA (`musicas/lacrimosa/arranjo_v2.py`)
- Audição da v1: "ficou bem bacana, mas… adicionar mais coisas que fazem música eletrônica funcionar… repensar a
  Lacrimosa, pegar a melodia mas… não só colocar eletrônica por cima… o storytelling da eletrônica: os beats, abaixa o
  volume etc."
- Os temas viram matéria-prima: suspiros (c. 1–2) = riff/loop principal; "Lacrimosa dies illa" (c. 3–4) = tema do drop;
  "judicandus" (c. 7–8) = build 1; c. 15–21 = breakdown 2 + build 2; Amen = fim. Frases de 16 compassos 4/4, elementos
  entrando e saindo (bumbo → chimbal na 2ª frase → palmas/shaker → ride só no drop), coro cantando só nos breakdowns
  (no resto: acordes "aah" e coro picotado em semicolcheias no "respiro").
- Automação: filtro do riff (250 Hz na intro → 7–8 kHz no fim dos builds → fecha no respiro e no outro), filtro do pad,
  volume geral (afunda nos breakdowns, sobe no drop), **1 tempo de silêncio antes de cada drop** (até a reverb some).
- 1º render da v2: o build 1 ficou mais alto que o drop 1 (−12,1 × −13,1 dB) e o "silêncio" vazava (−17,5 dB) → rufo e
  riser mais baixos, riser acabando no silêncio, reverb abafada nele, lead +2 dB, volume do build em 0,8.
- Energia final: groove −14,3, groove B −14,5, breakdown −16,8, build 1 −14,0, silêncio −38,7, **drop 1 −13,2**,
  respiro −17,2, build 2 −18,7, silêncio 2 −28,8, **drop 2 −12,3** (o ápice). 4:25.
- **v2**: `bash musicas/lacrimosa/fazer.sh v2` → `saida/lacrimosa-eclipse-v2.mp3`.
- Audição da v2: "Cara.... Incrível. de verdade. caralho. isso ficou absurdo" → **v2 aprovada** 03/12.
  O que funcionou (pra repetir nas próximas): temas como loops/ganchos em vez de tocar a partitura em ordem; frases de
  16; coro de verdade só nos breakdowns; automação de filtro e volume; silêncio de 1 tempo antes do drop; conferir a
  curva de energia (drop > build, silêncio < −30 dB).

## 03/12/2026 — vídeo
- Arte dele (`~/Área de trabalho/LACRIMOSA ELEOTRNICA KKK.webp`, 1344×756) → `musicas/lacrimosa/video/arte.webp`.
- `bash musicas/lacrimosa/fazer_video.sh` → `musicas/lacrimosa/video/Lacrimosa – Eclipse.mp4` (1080p, 12 fps, só a arte
  + títulos no modelo do Retronator, título dourado; "A Beat of Hope" no topo; cópia em ~/Vídeos). A arte é pintada,
  não pixel art: redimensionada com Lanczos (no Retronator é `-filter point`).
- Descrição com capítulos (tempos tirados da `FORMA`): `musicas/lacrimosa/descricao-youtube.txt`.

## 04/12/2026 — Dies Irae (Verdi, Messa da Requiem), v1 (`musicas/dies-irae/arranjo.py`)
- Pedido dele: "a do dies irae agora… o do Verdi, a partitura tá lá no Retronator". Dados: `dados/partes.json` = cópia da
  leitura conferida do Golden Irae (Retronator, `acervo/verdi-dies-irae/mega-drive/partitura/`; coro SATB + redução de
  piano, 91 c.). `partitura.py` tira dali vozes, escalas, trêmulos expandidos, martelos e a harmonia por meio compasso
  (`python partitura.py` imprime; c. 3–4 escritos à mão porque a linha é cromática em uníssono).
- Estilo: **dark/hard techno a 145 bpm** (o Dies irae é fúria, não lamento); 1 compasso da partitura = 1 compasso 4/4.
  Ele confirmou o método antes de rodar ("top pode girar"): repensar, não pôr batida por baixo.
- Forma: abertura fria nos martelos (c. 1–2, gran cassa nos contratempos 2 e 4) → intro/groove no riff ácido das escalas
  (c. 3–4) → "Dies irae" (c. 5–8) como acordes de coro + trêmulo → breakdown com o coro cantando (c. 5–10) → build 1 na
  sequência cromática (c. 31–38) → drop 1 (c. 1–8: martelos + riff + lead) → respiro (c. 21–28, coro picotado) →
  breakdown 2 (c. 54–61, p) → build 2 no pulso pp (c. 74–88) + escala subindo (c. 45) → drop 2 (c. 1–8 + c. 46–53 ff)
  → outro e fim nos martelos (c. 9–12). 1 tempo de silêncio antes dos drops.
- Motor: `nota_acid`, `nota_arco`, `nota_martelo`, `bumbo_duro`, `gran_cassa`. Render uma faixa por vez (pico 1,4 GB).
- Energia: abertura −14,6, intro −23/−17,5, groove −13, dies irae −13,3, breakdown −14,2, build −13,7, **drop 1 −12,3**,
  respiro −15,4, breakdown 2 −20,1, build 2 −20/−18,7, **drop 2 −10,7** (ápice), outro −13,5; silêncios vazios. 3:53.
- **v1**: `bash musicas/dies-irae/fazer.sh v1` → `saida/dies-irae-v1.mp3`. Aguardando o ouvido dele.
- Audição da v1: "não gostei… não passou a sensação dessa música… não é trance, não é dance, não é música pra fritar.
  É música PESADA. Punk, é o fim do mundo… a batida do fim de tudo." → **v1 recusada** (o 4/4 de pista não serve aqui).

## 04/12/2026 — v2: INDUSTRIAL / DARKSYNTH com alma de metal (`musicas/dies-irae/arranjo_v2.py`)
- Ele escolheu industrial/darksynth (Carpenter Brut, Perturbator, NIN) entre industrial, dubstep, DnB e trailer épico.
- 160 bpm (o andamento do Verdi), banda e não pista: bateria punk (D), skank frenético (S), meio-tempo (H), coração (K);
  caixa com gated reverb; golpes de metal. "Guitarras" de synth limpas distorcidas na faixa inteira (`distorcao`, um
  amp), dobradas L/R. Martelos = golpe da banda inteira + gran cassa, silêncio entre eles. Escalas = shred. "Dies irae" =
  tremolo picking do tema (black metal) + chug em Sol + coro (baixos dobrados 8ª abaixo). rall. no c. 44.
- História: fúria (c. 1–20) → peso (21–53) → o tremor pp (54–61, 74–88, coração acelerando, rufo e virada de tons) →
  1 tempo de silêncio → o fim (c. 1–12 de novo, como apocalipse) → último acorde de Sol menor e a fita parando (`fita_parando`).
- Energia: fúria −11 a −13, tremor −21/−19/−17, o fim −12,7 → −10,9 dB. 2:21. `bash musicas/dies-irae/fazer.sh v2`.
- Audição da v2: "não gostei tanto ainda". Pedido: "um remix… não começa com a batida, faz um remix de leve, vai levando
  até o início da música, tipo um crescendo em eletrônica; aí para. Aí vem o silêncio e começa o fim do mundo."
  Escolheu: orquestra sintetizada FIEL (não gravação real) + batidas pesadas seguindo o Verdi.

## 04/12/2026 — v3: o REMIX (`musicas/dies-irae/arranjo_v3.py`)
- Abertura de 32 compassos (0:00–0:48): riff das escalas (c. 3–4) num pluck filtrado → + bumbo no 1 e 3 e coro "aah"
  → + chimbal, caixa, sub e o tema (c. 5–8) num pluck → rufo + riser; filtro 280 Hz → 12 kHz, volume 0,25 → 1.
- 1 compasso de SILÊNCIO total (até a reverb), e o Verdi entra em 0:49,5 com o primeiro martelo.
- O Verdi fiel, c. 1–91 na ordem, ♩=160 com rall. no c. 44. Redução de piano → orquestra: escalas → violinos (cellos na
  mão esquerda, 8ª abaixo no forte); trêmulos → cordas; acordes/notas longas → metais no f/ff e cordas sempre;
  martelos (só c. 1–2, 11–12 e 40–43 — os acordes do pp não) → tutti + stab + tímpano + gran cassa. Coro com a dinâmica.
  Motor: `nota_metais`, `timpano`.
- Bateria por cima seguindo o Verdi: golpe com os martelos, rock nas escalas, pesado no "Dies irae" (c. 5–8, 15–18,
  46–53), meio-tempo em 21–30, um golpe por acorde em 39–43, tons no rall., rufo na escala do c. 45, some no p e vira
  coração (crescendo) no "Quantus tremor" 74–88.
- Energia: abertura −31,6 → −21 → −16,2 → build −14; silêncio vazio; Verdi −12; ff −11,6; p/pp −24,6; tremor −22,7. 3:14.
- Audição da v3: "cara, ficou zica kkk, ficou boa essa, tá aprovada" → **v3 aprovada** 04/12/2026.
  O que funcionou: a peça FIEL (na ordem do compositor) com a batida seguindo os acentos dela, e o remix eletrônico
  como abertura em crescendo que para em silêncio antes da peça entrar. Para peça furiosa, isso funcionou melhor que
  repensar em gênero de pista (v1) ou trocar a orquestra por guitarras (v2).

## 04/12/2026 — O Fortuna (Orff, Carmina Burana), v1: o REMIX (`musicas/o-fortuna/arranjo.py`)
- Na fórmula aprovada do Dies irae (peça de fúria/destino → remix fiel, não repensar em gênero de pista).
- Dados: `dados/partes.json` = cópia idêntica da leitura conferida do Golden Fortuna (Retronator,
  `acervo/orff-o-fortuna/mega-drive/partitura/`; coro SATB, 101 c.).
- Abertura de 32 compassos sobre o material do pp (c. 5–12): ostinato Ré–Lá num pluck filtrado + pad → + bumbo e coro
  "aah" → + tema do soprano num pluck, sub, chimbal, caixa → rufo + riser; filtro 280 Hz → 12 kHz, volume 0,25 → 1.
- 1 compasso de SILÊNCIO; o Orff entra em 0:47 com o "O Fortuna" (c. 1–4, mínima 60, fermata no c. 4).
- O Orff fiel, c. 1–101 na ordem, andamentos da partitura (mínima 60 / 126 / 144 / 160) e respirações. Orquestra como no
  arranjo do Retronator: pedal de Ré/Lá nos trombones e cordas graves na introdução; ostinato Ré–Lá em pizz (8ª acima
  do c. 29); cordas no pp, arco martelado no f subito (c. 61); metais dobrando o coro e glockenspiel no ff (c. 77–92);
  Ré maior martelado no fim (c. 93–101).
- Bateria por cima seguindo o Orff: golpes em cada acorde da introdução; no pp só tímpano baixo e um pulso que cresce
  (bumbo do c. 29, chimbal do c. 45); a batida inteira no c. 61; tudo + gran cassa no ff; martelos em cada mínima no fim.
- Energia: abertura −31,8 → −23,6 → −18,1 → build −15,9; silêncio vazio; "O Fortuna" c. 1–4 −12,6; pp −25,5 / −21,7;
  f −13,1; **ff −11,0**; fim −11,3. 3:33, −14 LUFS. Render: 56 s, pico 1,2 GB.
- **v1**: `bash musicas/o-fortuna/fazer.sh v1` → `saida/o-fortuna-v1.mp3`. Aguardando o ouvido dele.
- Audição da v1: "ficou muito boa :D … acho que essa dá pra dar uma pegada mais trance". Escolheu repensar (A), e não
  só trocar a bateria do v1 (B).

## 04/12/2026 — v2: TRANCE épico/uplifting (`musicas/o-fortuna/arranjo_v2.py`)
- 138 bpm, **1 bumbo por mínima do Orff**: as notas ficam intactas (3 bumbos por compasso de 3/2; 4 compassos do Orff
  = 3 de 4/4). O ostinato Ré–Lá vira o arpejo (pluck em semicolcheias + delay), seguindo a raiz do acorde.
- Acordes (o Orff é uníssono sobre o pedal): da melodia — Fá → Rém, Mi → Dó, Lá → Fá, Sol→Fá → Sol m, cadência → Lá
  (`ESPECIAL`), fim em Ré maior. Intro/groove: Rém Dó Rém Dó Si♭ Dó Sol m Lá.
- Forma: intro (bumbo + arpejo filtrado, baixo rolante no 9º compasso) → groove (palmas, chimbal aberto, pad bombeando,
  coro "aah") → **breakdown 1: "O Fortuna!" c. 1–4** no andamento lento original (golpes, metais, sem bumbo) →
  build 1: "Semper crescis" pp c. 5–28 (bumbo abafado, rufo + riser, filtro abrindo) → 1 tempo de silêncio →
  **drop 1: c. 61–76 ×2** (lead supersaw no soprano, 8ª acima na repetição; pad com trance gate; coro por baixo) →
  breakdown 2: pp c. 29–44 → build 2: c. 45–60 → silêncio → **drop 2: ff c. 77–92 ×2** (coro forte, metais, lead + 8ª
  abaixo, glockenspiel) → fim: Ré maior c. 93–101 em stabs em cada bumbo, último acorde.
- Energia: intro −16,6, groove −13,9, breakdown 1 −13,2, build 1 −17,4, silêncio −71, **drop 1 −12,6**, breakdown 2
  −18,5, build 2 −15,5, silêncio −71, **drop 2 −11,1** (ápice), fim −11,5. 4:19. Render 96 s, pico 1,6 GB.
- **v2**: `ARRANJO=arranjo_v2.py bash musicas/o-fortuna/fazer.sh v2` → `saida/o-fortuna-v2.mp3`. Aguardando o ouvido dele.
- Audição da v2: "ficou muito boa :D" → **v2 aprovada** 05/12/2026. Ao contrário do Dies irae, aqui o trance (pista)
  funcionou: o O Fortuna é destino/roda girando, não fim do mundo; e a forma de trance já existe na peça (pp → f subito → ff).

## 05/12/2026 — vídeos do Dies Irae (v3) e do O Fortuna (v2)
- Artes dele (`~/Área de trabalho/Dies Irae.png` e `Fortuna.png`, 1672×941, agora em `~/Imagens`) →
  `musicas/<peça>/video/arte.png`. `bash musicas/<peça>/fazer_video.sh` → `video/Dies Irae.mp4` e `video/O Fortuna.mp4`
  (modelo da Lacrimosa: 1080p, 12 fps, título dourado; cópia em ~/Vídeos). Título provisório = nome da peça.
- `descricao-youtube.txt` com capítulos: as letras vêm das descrições do Retronator (mesma partitura), convertidas pro
  compasso nas nossas versões (Verdi: c. n entra em 0:49,5 + (n−1)·1,5 s, +0,5 s depois do rall. do c. 44).
- Atenção: Orff morreu em 1982 — Carmina Burana NÃO é domínio público (Schott); no YouTube deve cair em Content ID.
- Nomes (dele, 05/12): **Dies Irae – Year 3022** e **A Beat of Fortuna**. Vídeos refeitos, descrições e metadados dos
  mp3 (`fazer.sh`) com os nomes novos.

## 05/12/2026 — Hope (dai, Umineko When They Cry), v1: UPLIFTING TRANCE (`musicas/hope/arranjo.py`)
- A música do nome do canal. Pedido dele: "hope é literalmente esperança… tem que trazer uma energia positiva do
  caralho". Ofereci uplifting trance × progressive house de festival × euphoric hardstyle; ele pediu minha opinião:
  **uplifting trance** — o Hope já tem a forma do gênero (caixinha pp → refrão f → ponte baixando ao p → refrão ff →
  clímax 8ª acima) e o refrão é Rém–Si♭–Fá–Dó (vi–IV–I–V), a progressão do gênero.
- Dados: `dados/notas.json` = cópia da leitura conferida do Retronator (`acervo/umineko-a-bit-of-hope/`, piano de
  Maelstrom, 98 c., 4/4). Melodia = voz de cima da mão direita; acordes por meio compasso = baixo que a mão esquerda
  ataca no tempo 1/3 + tríade diatônica de Fá maior (o 2º meio só muda se o ataque for grave; senão é arpejo);
  c. 43 = Ré maior (Picardia, escrito), c. 51 = Ré7/Lá.
- 138 bpm, 1 compasso do Hope = 1 da pista. Instrumentos novos (no arranjo): `caixinha` (caixinha de música, parciais
  inarmônicos) e `piano` (harmônicos, martelo, 2 cordas).
- Forma: intro (a caixinha c. 1–8 ×2 + bumbo; baixo rolante no 2º giro) → groove (palmas, arpejo, pad) → breakdown 1:
  tema A no piano (c. 12–19) → build 1: motivo grave (c. 20–27) + arpejo abrindo + rufo → silêncio → **drop 1: refrão
  c. 28–43** (lead supersaw + 8ª abaixo, pad com trance gate) → breakdown: a ponte no piano + cordas + coro (c. 44–51) →
  build 2: c. 52–59 com o lead abrindo o filtro → silêncio → **drop 2: refrão ff c. 60–74 + clímax c. 75–83** (ride,
  coro, a caixinha dobrando a melodia) → outro c. 84–98 (bateria sai no meio) → a caixinha sozinha e um Fá maior.
- 1º render: drop 1 empatado com groove e build 2 (−13,3) → groove, builds mais leves, drop 1 com lead dobrado.
  Energia: intro −16,2, groove −14,0, breakdown 1 −17,9, build 1 −14,3, silêncio −73, **drop 1 −12,5**, ponte −15,3,
  build 2 −13,9, **drop 2 −12,1, clímax −11,9** (ápice), outro −14,1, fim −19,4. 3:51.
- **v1**: `bash musicas/hope/fazer.sh v1` → `saida/hope-v1.mp3`. Aguardando o ouvido dele.
- Audição da v1: "ficou muito bonita. Pura good vibes, zica demais" → **v1 aprovada** 05/12/2026 de primeira.
  O que funcionou: escolher o gênero pela emoção (esperança → uplifting) e seguir a forma que a peça já tinha.
- Nome (dele): **A Beat of Hope** — o mesmo do canal. Vídeo com a arte dele (`A Beat of hope.webp`, Beatrice no jardim
  dourado com borboletas; 1344×756, agora em ~/Imagens) → `bash musicas/hope/fazer_video.sh` →
  `video/A Beat of Hope.mp4` (cópia em ~/Vídeos). Linha de cima: "música repensada…" (não é clássica). Descrição com
  capítulos em `descricao-youtube.txt`. Obs.: a música é de dai/07th Expansion, não é domínio público.

## 05/12/2026 — God-Shattering Star (Takeru Kanazaki, Fire Emblem: Three Houses): EPIC HARD TRANCE + RAVE
- Pedido dele: "versão épico trance pesadíssima… a batida que despedaça os deuses"; achou que a peça precisaria de
  menos mudanças que as outras pra virar eletrônica — e precisou mesmo: ela já tem drops, breakdowns e builds.
- Partitura: transcrição orquestral do Noteflight em PDF (15 pautas, 325 c., 90 págs.), em `dados/partitura.pdf`.
  **Leitor vetorial próprio** (`ler_pdf.py`, pymupdf): os símbolos são paths vetoriais, reconhecidos pela assinatura
  (largura × altura × tipos de item); hastes, traves (busca na página toda: traves entre pautas), bandeirolas, pontos,
  ligaduras (arcos), quiálteras (número + colchete em traço, ou trave), pausas (semibreve × mínima pela linha da pauta
  em que pendura), claves (inclusive dó), armaduras e acidentes por compasso, linhas suplementares (cabeça fora da
  pauta segue a suplementar). Tempo: colunas por haste, divisão em vozes, e combinações de quiálteras testadas até
  cada voz somar 4. **99,35 % dos compassos-pauta fecham** (os 32 restantes: bateria e notação ambígua).
  Trompa (Fá, −7) e trompete (Si♭, −2) saem da diferença de armadura em relação ao piano.
- Conferência de alturas: "concordância vertical" (a classe da nota soa em outra parte ao mesmo tempo) — cello 95 %,
  contrabaixo 100 %, trompete 94 %. Bug achado: acidente de nota confundido com armadura (raio 3,5 → 6 pt).
  As partes "baixas" (viola, trombone, piano) estavam certas — são ostinatos com notas de passagem.
- Andamentos: mínima = 70 → 90 (c. 10) → 70 (c. 14) → **83 (c. 23), ou seja ♩ = 166**. Ele escolheu manter o
  original ("a original é muito braba") em vez de 150.
- A peça tem dois giros: c. 179–322 = c. 29–172. Ordem da faixa: c. 1–161 (1º giro) → c. 312–324 (final do 2º giro,
  onde os giros divergem) → golpe final em Fá♯ m. A pulsação da bateria do Kanazaki é ternária (tercinas) → baixo
  galopando em tercinas e trance gate em tercinas (12 por compasso), não em semicolcheias.
- **v1** (`arranjo.py`): metais → lead supersaw + serra rasgada (trombone), piano → pluck, cordas → supersaw
  picotado, tenor → coro, contrabaixo → baixo galope, bumbo reto distorcido, bateria da partitura por cima, rufo +
  riser + 1 tempo de silêncio antes dos drops (c. 37, 85, 123). Audição: "gostei, apenas adiciona mais aquela pegada
  de música de rave mesmo… o som de rave e as pedradas de um eletrônico mesmo".
- **v2** (`arranjo_v2.py`): + hoover (dobra o tema do trompete 8ª abaixo, pitch subindo no ataque), rave stabs
  (órgão + serra, no 1 e no contratempo de cada meio compasso nos drops e nos golpes longos de metais da abertura),
  acid 303 em tercinas com o filtro abrindo nos builds, sirene de hoover antes de cada drop, palmas no 2 e 4, bumbo de
  rave. Energia: abertura −20,6, groove −14,1, **drop 1 −11,5**, respiro −18,1, **drop 2 −11,8**, breakdown −18,6,
  **drop 3 −11,1**, final −11,8; silêncios < −60. 4:25.
- Audição da v2: "ficou brababo demais… pode deixar salva essa versão e vou postar" → **v2 aprovada** 05/12/2026.
- Nome: **God-Shattering Beat** (do arquivo da arte dele, `GOD-SHATTERING-BEAT.webp`, agora em ~/Imagens).
  `bash musicas/god-shattering/fazer_video.sh` → `video/God-Shattering Beat.mp4` (cópia em ~/Vídeos); descrição com
  capítulos em `descricao-youtube.txt`. Não é domínio público (Nintendo/Koei Tecmo): risco realista é Content ID.
- Ideia dele: pôr a voz da original (o coro "em latim" — na verdade língua inventada do jogo; a letra cita Fódlan).
  Ele aceitou a Nintendo monetizar ("só quero fazer"). 1º link era um cover em metal (FamilyJules, inglês) → avisei e
  ele mandou a OST (youtube xsy6l1Dhh2M, 8:20).
- Pergunta dele: "por que a nossa tem 4 min se a música tem 8?" → a OST toca os dois giros; eu tinha cortado o 2º.
  E no 2º giro o coro canta em outros lugares (c. 166–177 e **c. 187–202, por cima do drop 1**, e c. 232–239) →
  a v3 vai inteira.
- **v3** (`arranjo_v3.py`, `separar_voz.sh`): demucs (htdemucs, 2 stems) tira o coro; rubberband faz uma 8ª abaixo.
  A gravação tem grade fixa de **1,44 s por compasso (♩ = 166,7)** do c. 23 em diante (c. 23 em 40,63 s; desvio
  ≤ 10 ms em blocos de 16 c.; cuidado: a correlação de ataques só acha a fase módulo 1 tempo — o c. 23 certo saiu pelos
  golpes de metais). A abertura (c. 1–22) é rubato: mapa por âncoras (golpes medidos). O arranjo inteiro passou a
  usar esse tempo, e a voz é copiada da gravação por trechos de compassos seguidos (cortando nos silêncios antes dos
  drops). Voz: HP 90 + 8ª abaixo (×0,55, LP 2,5 kHz), tanh leve, sidechain 0,15, reverb 0,55. 8:05.
  Os WAV da voz ficam fora do git (`dados/voz-*.wav`, regerados por `separar_voz.sh`).
- Audição da v3: "ficou muito bom. Essa é a versão definitiva :D a voz realmente deu uma diferença" → **v3
  definitiva** 05/12/2026. Vídeo e descrição (29 capítulos) refeitos com a v3.

## 05/12/2026 — A Beat of Joy: Beethoven 9, 4º movimento, EUPHORIC TRANCE com as vozes originais (`musicas/joy/`)
- Pedido dele: "a nona inteira reinterpretada… e obviamente ela precisa das vozes originais por cima". Recomendei o
  4º movimento inteiro (o hino + todas as vozes; ele já cita os outros três) — aceito. Estilo: "obviamente euphoric
  uplifting… um hino à alegria". Gravação escolhida por ele: LSO/Pappano, Barbican 2025 (YouTube fzyO3fLV5O0, 23:56).
- Notas: `dados/notas.json` = a leitura do 4º movimento feita no Retronator pro "A Bit of Joy" (grade do CCARH,
  939 c.). Alinhamento grosso: `alinhar.py` (copiado do Retronator; DTW de croma 0,2 s).
- Vozes: demucs nos 24 min de uma vez foi morto por falta de memória (7 GB) → em 5 pedaços de 5 min com sobreposição
  (`separar_voz.sh`). Atenção: /tmp aqui é tmpfs (RAM) — áudio grande vai pra `dados/` (WAV fora do git).
- **Sincronia batida × coro** (o difícil: o maestro varia o andamento): DTW fino com janelas livres comprime e pula
  (descartado); rastreador de batida do librosa se prende a contratempo/colcheia de 6/8; pente que anda perde a contagem.
  O que funcionou (`batidas.py`): só nos trechos com batida e sem mudança brusca; batidas POR COMPASSO (compasso mal
  somado na leitura não desloca); grade por janelas de 32 batidas (período ±8 % do mapa fino, curvatura e fase pelos
  ataques da orquestra separada + consoantes da voz separada); a contagem corrigida em batidas inteiras pelas âncoras
  (entradas das vozes medidas na voz separada: `dados/ancoras.json`); com ≥ 2 âncoras, a grade fica presa nelas
  (pontas exatas, curva do andamento pelos ataques). Trechos só de orquestra: pontas presas no mapa fino. Resultado:
  0–95 ms nas entradas das vozes. A faixa segue a gravação; a voz entra 1:1, sem esticar.
- Render em blocos de 120 s com as faixas em disco (memmap; 24 min não cabem na RAM), reverb por sobreposição-soma.
- v1 (24:02, com a intro inteira). Audição: "tá ficando muito bom", mas (1) "a voz tem que ser o foco… a voz some um
  pouco lá pelos 7 minutos", (2) "a intro pode tirar… só um crescendo como fizemos pro Dies Irae até começar o refrão
  conhecido… intro longa demais não combina com música eletrônica", (3) "adiciona mais efeitos de trance…
  progressivamente já no início (ficou muito música clássica ainda)… sem drop ainda, deixa pros momentos grandes".
  Achado meu: o drop do hino (c. 165) tinha o lead no 1º violino, que ali só acompanha — a melodia é das madeiras.
- **v2** (21:25): crescendo de 24 c. a 140 bpm com o hino em tutti (c. 165–172) e o acorde da fanfarra como pedradas →
  1 tempo de silêncio → o hino (c. 93) escalando (pulso abafado + arpejo de filtro fechado → hi-hat → bumbo e baixo →
  filtro escancarado no drop; riser a cada 8 c.). Voz: +2,5 dB, presença 3,2 kHz, compressão; ducking de até −6 dB
  nos synths pelo contorno da voz (bumbo e baixo firmes); coro sintetizado bem mais baixo. Melodia do drop = flauta.
- Audição da v2: "ficou incrível" → **v2 aprovada** 05/12/2026. Nome: **A Beat of Joy**. Arte dele
  (`9TH SYMPHONY.webp`, Beethoven regendo um coliseu futurista) → `bash musicas/joy/fazer_video.sh` →
  `video/A Beat of Joy.mp4` (cópia em ~/Vídeos); descrição com capítulos e créditos da gravação em `descricao-youtube.txt`.

## 05/12/2026 — Grand Pas de Deux (Tchaikovsky) como EPIC UPLIFTING TRANCE (`musicas/pas-de-deux/`)
- Pedido: "uma mais fácil, mais curta… pas de deux, balé versão trance". Notas = a leitura da redução pra piano
  (Gilad Arnon) feita no Retronator ("Grand Pas de 16 Bits"), 74 c.
- 132 bpm = 2 × ♩ 66: 1 semínima = 2 batidas, a melodia no andamento original. As sextinas da harpa viram tercinas da
  pista → baixo galopando em tercinas enquanto a harpa toca (c. 1–24); 16 avos rolantes nos drops.
- Forma: harpa filtrada → galope → tema (pluck + piano) → breakdown c. 25–37 (−2,9 dB de automação) → build c. 38–40
  → silêncio → DROP 1 c. 41–57 (cadência da harpa c. 46 = respiro) → DROP 2 c. 58–65 (metais, coro, lead em 3 oitavas)
  → subida c. 66–67 → final c. 68–72 → acordes de Sol maior com tímpano.
- v1 (4:37): "ficou legal, mas… aquele toquinho dadada dadada que parece que tá rodopiando… ficou baixo demais" = a
  harpa (sextinas). v2: harpa +5 dB, força cheia e filtro aberto nos drops, menos sidechain e eco.
- Audição da v2: "pra mim é a melhor de todas. incrível" → **v2 aprovada** 05/12/2026. Vídeo: falta a arte.
- Nome escolhido: **Passa o Beat - Tchaikovsky**.
- Vídeo com a arte (`Pas de Deux.webp`: dois robôs dançando num salão de gelo) → `bash musicas/pas-de-deux/fazer_video.sh`;
  descrição com capítulos em `descricao-youtube.txt`.

## 05/12/2026 — In the Hall of the Beat King: Grieg como hard trance que ACELERA (`musicas/mountain-king/`)
- Pedido: "aumenta um pouquinho com uns drops, remix… slow slow no começo e ir acelerando, que nem a música faz, só
  que ainda mais". Notas = a versão para piano do próprio Grieg (Mutopia #1888), lida no Retronator, 88 c.
- Mapa de tempo por seção (bpm linear por tempo, integrado): fermata 66 → c. 2–17 70→84 → c. 18–33 84→102 →
  c. 34–49 102→128 → silêncio → DROP 1 c. 50–73 132→150 → **remix**: breakdown c. 34–41 (150) + build c. 42–49
  (150→155) → silêncio → DROP 2 c. 50–73 155→170 → golpes c. 74–85 170→178 (os sfz com o silêncio do Grieg entre eles)
  → trêmulo c. 86–87 → golpe final. 4:23.
- Timbres: o tema no acid grave + sub (pp) → pluck + acid (pizzicato) → lead com filtro abrindo → hoover + supersaw
  (drops); as apojaturas = "gritos" no hoover; stabs, sirene e bumbo de rave da God-Shattering v2 (`rave.py`).
  Automação de volume: começo a −20 dB subindo com o andamento; breakdown −19 dB.
- Nome escolhido: **In the Hall of the Beat King**. Pediu os vídeos dos dois → **v1 aprovada** 05/12/2026; vídeo com a
  arte (`Beat king.webp`: o rei troll de DJ no trono da caverna) e descrição com capítulos.

## 05/12/2026 — Bach - Toca o Beat e Passa: Toccata e Fuga BWV 565 como dark psytrance (`musicas/toccata/`)
- Notas = a partitura do Retronator (Mutopia #1780, 143 c.: Manual D, Manual E, Pedal). Ideia: a abertura crua no
  órgão e depois explodir; a fuga cresce camada por camada, a cada voz que entra.
- Mapa de tempo por seção (como no Beat King): abertura c. 1–3 livre (50→46, fermatas) → corridas, figura sobre o Lá
  e arpejos a 145 → ponte 120→100 → silêncio → fuga c. 30–51 → DROP 1 c. 52 (o tema no pedal) → breakdown c. 74–81
  (só a mão esquerda) → build c. 82–86 → DROP 2 c. 87 → pedal solo c. 110 → DROP 3 → recitativo c. 130–132 livre no
  órgão → PRESTO c. 133–140 145→150 → molto adagio. 4:55.
- Timbres: órgão aditivo (16' a 2' + chiff) nas partes livres; na fuga ME → acid, MD → acid com delay, pedal → reese
  distorcido + órgão 16'; nos drops supersaw, coro escuro e stabs; hoover no Presto (`rave.py` do Beat King).
  Automação de volume: fuga entra a 0,55 e cresce; breakdown −21 dB contra drops a −12 dB.
- Nome escolhido: **Bach - Toca o Beat e Passa**. **v1 aprovada** 05/12/2026 ("ficou brabo").

- Nome trocado para **Bach - Toca o Beat e Passa**; vídeo com a arte (`Bach -Tocha e passa.webp`: um organista numa
  catedral gótica cyberpunk, lua vermelha, ondas de som saindo dos tubos), título em roxo.

## 05/12/2026 — Devil's Beat: o Trilo do Diabo (Tartini) como psytrance (`musicas/trilo/`)
- Pedido: "psytrance com o violino insano… parecer que o diabo tá no violino e no DJ ao mesmo tempo". Notas = a grade
  violino + piano lida no Retronator (353 c., cadência de Auer).
- Mapa de tempo por seção, agora com compassos de qualquer tamanho (12/8, 2/4, C, anacruse, cadência): Larghetto
  ♩. = 72,5 (= 145/2), galope em tercinas → Allegro a 145 (groove → build → DROP 1) → Grave/Allegro assai alternados
  (graves livres a 60→52 entre os DROPs 2, 3 e 4; o 3º grave acelera até 92 como build) → rit. → cadência livre →
  Moderato acelerando → rewind → DROP FINAL (Allegro vivace, 150) → Larghetto → Adagio. 8:41.
- Violino sintetizado (serra + vibrato + ruído de arco + picos de corpo em 300 Hz e 2,9 kHz); os 230 trinados são
  trinados de verdade (14 trocas/s, meio tom ou tom conforme as notas em volta). Nos drops, um "violino do diabo"
  distorcido uma oitava abaixo; hoover no drop final. Na cadência sem piano, a harmonia sai dos acordes do violino.
- O DJ: scratch (um pedaço do violino indo e voltando) a cada 16 c. dos drops, tape stop antes dos graves, rewind antes
  do drop final, note repeat em fusas nos builds; o filtro do acid segue o p/f da partitura.
- Nome escolhido: **Devil's Beat**. **v1 aprovada** 05/12/2026 ("ficou boa"); vídeo com a arte (`Rave.webp`: o
  Tartini de DJ e o diabo tocando violino atrás dele, numa catedral em ruínas), título em roxo.


## 06/12/2026 — Tudo Que Você Podia Ser (Lô Borges / Márcio Borges; Milton, Clube da Esquina, 1972): PROGRESSIVE TRANCE com a voz do Milton (`musicas/tudo/`)
- Pedido: "sair da música clássica um pouco… Clube da Esquina versão trance… o começo é bem icônico então podemos
  deixar, mas aí vamos no trance", com a voz original (youtube v43du81eZHw = a mesma master do MP3 do álbum, 176 s).
  Sugeri um estilo por faixa do disco (Clube nº 2 = vocal trance, Lilia = psytrance, Trem de Doido = acid psy,
  Nada Será Como Antes = euphoric…); pra esta, progressive/melodic trance (saudade, não euforia).
- Andamento: a gravação vai de ~92 a ~100 bpm (a banda acelera); ele topou o caminho "acelerar como no Beat King":
  a gravação intocada no começo, depois acelera até 126, e a voz do Milton é esticada (rubberband, mesma altura).
- Dados: `dados/partitura.txt` = a leitura do Retronator (lead sheet MuseScore + riff do solo do Chediak);
  `batidas.py` → `dados/batidas.json` (librosa + alisamento quadrático local); `separar_voz.sh` (yt-dlp + demucs
  4 stems, fora do git); `voz.py` → `dados/voz/seg-*.wav` (cada trecho entre silêncios com UM fator de tempo, a reta
  ajustada nas batidas dele; resíduos ≤ 75 ms depois de cortar o verso 2 em A e B).
- **Achado:** a banda pôs um tempo a mais no interlúdio (31–39 s): verso 1 em fase 0, do verso 2 em diante o 1º tempo
  cai nas batidas ≡ 1 (mód. 4). Conferido pela melodia (pyin × partitura, deslocamentos de ⅛ de tempo): antes do
  conserto a voz caía +0,875–1 tempo atrasada; depois, dentro de ⅛ (a antecipação do próprio Milton).
  O Milton canta o RIFF em falsete no fim da gravação (150–171 s) → vai por cima do drop 2.
- Forma: original (violão c. 1–4 intocado, +5 dB; verso 1 com pulso abafado, pad, sub, arpejo entrando) → ponte
  (o violão sai) → acelera 92→126 (o riff aparecendo, rufo) → silêncio → groove (riff) → verso 2 (Milton) → refrão
  (build; o "lá" dele fica sozinho no silêncio) → DROP 1 (riff no lead + a linha "fá mi ré dó…") → breakdown (verso 3:
  piano, cordas) → build (refrão 2) → silêncio (a voz segue) → DROP 2 (Milton em falsete + lead em 3 oitavas, ride,
  coro) → outro → silêncio → o violão da gravação de volta (c. 1–4) e um Ré menor.
- Energia: original −17,6, acelera −18,9, groove −17,0, verso −16,8, refrão −15,7, **drop 1 −14,8**, break −17,2,
  build −15,7, **drop 2 −14,0**, outro −19,7, fim −22; silêncios < −68 dB (o antes do drop 2: só a voz, −24,7). 4:01.
- **v1**: `bash musicas/tudo/fazer.sh v1` → `saida/tudo-v1.mp3`. Aguardando o ouvido dele.
- Audição da v1: "ficou zica, exceto… a voz tá acelerada demais… quando ele cantar a música tem que ser lenta no ritmo
  da original… na hora que ele faz 'tudo que você consegue ser, ou nada'… o drop tem que ser quando ele fala isso".
- **v2** (`arranjo_v2.py`; `voz.py` e a voz esticada saíram): a voz entra 1:1 e, do verso 2 ao drop 2, a pista segue
  a grade da gravação (92→100 bpm), como no Joy; o violão da banda (stem "other") baixinho por baixo. Os trechos a 126
  ficaram só onde ele não canta: acelera → DROP 1 → **tape stop** (2 tempos) → o tempo da gravação.
  Cada estrofe fecha com "…ser" (ré longo) + fá–sol–lá ("sem medo" / "na estrada" / "ou nada"), e o lá cai no 1º
  compasso do riff (Dm7, conferido pelos acordes). Última estrofe: "…ser" até a batida 215,5; "ou" 216,75; "na" 219;
  "da" 220,75 → a pista para na 216,5, **o Milton sozinho no "ou na-"**, e o DROP 2 entra na 221, no "da", com o riff;
  depois o falsete dele (237–269) por cima do lead. A voz ganhou sala própria (não cala no silêncio).
  Depois do drop 2: acelera 100→126 → DROP 3 (riff em 3 oitavas) → outro → o violão da intro. 4:30.
- Energia: drop 1 −14,2, verso 2 −16,3, refrão −14,8, verso 3 −15,3, riff C −19,3, final −14,2, "ou na-" (só a voz)
  −14,4, **drop 2 −13,3**, drop 3 −13,4, outro −18,2. `bash musicas/tudo/fazer.sh v2` → `saida/tudo-v2.mp3`.
- Audição da v2: "ficou muito bom pqp" → **v2 aprovada** 06/12/2026. Nome dele: **O Que o Trance Podia Ser**.
  Arte dele (`clube da esuiqna.png`: os dois meninos da capa do disco numa paisagem futurista em pixel art) →
  `bash musicas/tudo/fazer_video.sh` → `video/O Que o Trance Podia Ser.mp4` (cópia em ~/Vídeos); descrição com
  capítulos em `descricao-youtube.txt`. Plano dele: fazer o Clube da Esquina inteiro.

## 06/12/2026 — Clube da Esquina nº 2 (Milton Nascimento / Lô Borges, 1972): VOCAL TRANCE com o vocalise do Milton (`musicas/clube2/`)
- Pedido: "vamos de Clube da Esquina 2 e obviamente vai o vocal" (youtube Lexd2xvMpxY = a master do disco, 219 s).
- A faixa inteira segue a gravação 1:1 (lição da Tudo). Tempograma: 152 firme do começo ao fim; acentos com período
  de 8 batidas (nada de ternário) → 4/4 lento a ♩ = 76, e a pista a **152 bpm com o bumbo em cada colcheia** da
  banda: o vocalise fica em meio-tempo por cima. Compasso da gravação = 8 batidas = 2 da pista.
- **Afinação**: a fita está ~+0,26 semitom (librosa.estimate_tuning no stem "other") → `S.mtof` deslocado no arranjo.
  (Conferido também na Tudo: other −0,22, voz +0,33 — inconsistente pelo vibrato; ficou como estava, aprovada.)
- `harmonia.py` → `dados/harmonia.json`: croma CQT do stem "other" + baixo de 4 em 4 batidas, com a afinação, restrito a
  Ré maior; os pads tocam as 3–4 classes mais fortes (seguem a orquestra, sem depender da cifra). Partitura do
  Retronator (`dados/partitura.txt`, 11.txt) só pro refrão do lead (A-fim; 1 semínima = 2 batidas).
  Bug: o leitor cortava no "#" de dó# (comentário) → só linhas que começam com # são comentário.
- Drops nos momentos dele: refrão "lá–si–dó#…" com o "lá–si" nas batidas 130–131 → silêncio 128–131 (só o "lá–si")
  → DROP 1 na 132; igual no 2º refrão (silêncio 320–323, DROP 2 na 324, depois o refrão no lead); a subida longa do
  Milton (392–427) = build 3 → DROP 3 na 428, quando ele chega no dó# agudo; a nota longa (482–512) e o último refrão
  por cima do drop; outro com o refrão no lead (batidas 534–600) → Ré com sétima maior. A orquestra (stem other)
  aparece na intro e no breakdown.
- Energia: intro −18,2, frase 2 −15,3, **drop 1 −13,8**, parte A −15,5, break −16,4, **drop 2 −12,7**, subida −13,0,
  **drop 3 −11,1**, outro −17,2. 4:07. **v1**: `bash musicas/clube2/fazer.sh v1` → `saida/clube2-v1.mp3`.
- Audição da v1: "caralho, essa eu me arrepiei de verdade. incrível… o Bituca… é uma entidade da música" → **v1
  aprovada** 06/12/2026, de primeira. O que funcionou: a pista inteira no tempo da gravação (152 = colcheias), a voz
  1:1 em primeiro plano, os silêncios com só o "lá–si" dele antes dos drops, e o drop 3 no agudo da subida.

## 06/12/2026 — Clube da Esquina nº 2 COM A LETRA, na voz do Flávio Venturini (`musicas/clube2-letra/`)
- Pedido: "uma versão com a voz… a letra é muito icônica… 'Porque se chamava homem'… sonhos sonhos sonhos alinhando
  com dobre e subindo… aí vem o drop NÃO ENVELHECEM". Voz: Flávio Venturini (preferência dele; youtube RteUq24s1gA,
  canal oficial, 269 s). Ofereceu "sintetizar a nossa voz": expliquei que voz cantada com letra, bonita, não sai da
  nossa síntese (sairia robô) — só como efeito (vocoder/coro).
- Gravação de estúdio com banda: 141 colcheias/min firmes, período de 8 (4/4 lento a ♩ ≈ 70), **Dó maior** (um tom
  abaixo do Milton: F7M → Em7), afinação 440 (`harmonia.py` com Dó maior e AFIN 0). A bateria da gravação para em ~248 s
  (o último "mais um dia" é só com a banda).
- Palavras: **faster-whisper** (small, int8, CPU; venv descartável no scratchpad; o `av` novo não aceita o arquivo →
  áudio passado como array) com word timestamps, conferidos sílaba a sílaba por pyin/energia: "sonhos" R 143–145,
  "e sonhos" 146,5–149, **"não" 149,25**, "en-ve-lhe-cem" 150–154; "rio, rio, rio" até R 315; "gente, gente…" até R 443.
- **A inserção**: depois do 1º "sonhos" (R 148) entram 16 batidas novas: "sonhos" picotados (o 1º e o 2º alternando,
  depois só o 2º), a cada 2 → 1 → ½ → ¼ de batida, subindo pela escala (0, +2, +4, +5, +7, +9, +12; rubberband com
  formante preservado), dobrados (8ª abaixo; 8ª acima no fim), rufo e riser; 1 batida de silêncio (a sala da voz cala
  também) → DROP 1 com o "NÃO" colado no 1º tempo (o "e sonhos" original sai); dali a gravação segue 1:1, 6,8 s atrasada.
- Drops 2 e 3 nas repetições da própria letra: "rio, rio, rio" → silêncio → DROP 2 (R 316, o refrão no lead no
  instrumental); "gente, gente…" → silêncio → DROP 3 (R 444) com os refrões "E lá se vai mais um dia" por cima; no fim a
  bateria da gravação para e a pista também: o último refrão com a banda e o baixo da gravação, num Dó com sétima maior.
- Energia: intro −19,2, verso 1 −16,2, sonhos −14,9, **drop 1 −14,4**, groove −16,2, refrão 1 −15,5, verso 2 −15,9,
  **drop 2 −14,0**, verso 3 −15,6, **drop 3 −14,1**, final −15,4. 4:40. **v1**: `bash musicas/clube2-letra/fazer.sh v1`.
- Audição da v1: "ficou magnífico" → **v1 aprovada** 06/12/2026, de primeira. Os "sonhos" picotados subindo + o drop
  no "NÃO" funcionaram como ele imaginou. Vídeo: falta nome e arte.

### v2 — as metralhadoras e os drops insanos (`arranjo_v2.py`)
- Pedido: os "sonhos" da v1 "não ficaram legais: tem que ser bem frenético e indo crescendo… aí aumenta a voz como se
  ele tivesse gritando e repete SONHOS NÃO ENVELHECEM… a música vai acelerar e começar batidão… o drop tem que ser
  insano"; e "todas as partes que repetem (gente gente gente, rio rio rio) vão ser drop insano… vai acelerar mais… dá
  uma remixada e volta pras calmas".
- Forma nova: a gravação (voz 1:1, 141) com **três inserções**, uma por palavra repetida — A "sonhos" (R 148),
  B "rio" (R 304), C "gente" (R 428). Cada uma: **metralhadora** (16 batidas: picotes a 1, ½, ¼, ⅛ de batida, subindo
  pela escala até a 8ª, dobrados à 8ª abaixo/acima, abrindo no estéreo) → **grito** (a voz realçada, saturada, com a
  8ª de baixo, sala grande e eco) → 1 batida de silêncio → **drop insano** (bumbo duro, acid, acordes-martelo, gate,
  coro, o refrão no lead) num **andamento próprio que acelera**: A 146→150, B 152→160, C 160→170 (96 batidas) →
  **tape stop** → a gravação volta calma (banda, baixo da gravação, cordas, piano) de onde a frase acabou.
  A: grito "SONHOS NÃO ENVELHECEM", "SONHOS" + "so-so-so" subindo, drop no "NÃO ENVELHECEM" (de novo no meio do drop);
  B: grito o "RIOOO" longo, drop "RIO! RIO! RIOOO"; C: "ENTÃO A GENTE" ×2 + "gente" picotado, drop "GENTE! GENTE-GENTE!".
  A voz nunca é esticada: nas inserções a grade é livre e só entram picotes/gritos colados inteiros.
- 6:17 não cabia nos ~1,5 GB livres (morto pelo OOM): cada faixa agora é processada só no trecho onde toca, os
  reverbs em blocos (overlap-add), mix/sala em `.npy` memmap no disco (~/.cache/beatnator), master por canal; pico 1,2 GB.
- Volume geral por seção (calmas ×0,66–0,7) pra os drops saltarem: calmas −18,5, grooves/refrões −16, **drops A −13,1,
  B −11,8, C −11,8**, gritos −12, silêncios −70. **v2**: `ARRANJO=arranjo_v2.py bash musicas/clube2-letra/fazer.sh v2`.
- Audição da v2: "que maravilha, ficou lindo" → **v2 aprovada** 06/12/2026. A forma metralhadora → grito → silêncio →
  drop acelerando → tape stop → calma funcionou; vale como receita pras outras faixas com palavras que se repetem.

## Os Tambores da Liberdade — Drums of Liberation (One Piece, Kohei Tanaka) — 06/12/2026
- Começou por outra ideia: "a gente precisa de uma forma de adicionar vozes reais pras músicas". Duas tentativas:
  - **Canto sintetizado** (`motor/voz.py`): bancos DiffSinger do Team BRAPA (Apollo, Reo, Yohji; pt-br) e do tigermeat
    (TIGER, TRITON; inglês) rodando direto em ONNX, sem OpenUtau; sílaba = (início, duração, altura, fonemas BRAPA).
    Usado pra FALA na 1ª intro: **recusado** — "muito robótico, deu na cara que é IA". Fica no motor pra canto, sem uso.
  - **Fala + sussurro** (`motor/fala.py`): Kokoro (pt-br, local) e o sussurro feito em cima (envelope espectral da fala
    alisado pelo cepstro, aplicado em ruído). **Aceito**: "deixa o sussurro, mais baixo e aumentando".
  - Tudo em `vozes/` (5 GB, fora do git: as licenças proíbem redistribuir; uso pessoal sem lucro, crédito ao banco).
- A ideia dele: uma batida bem sutil, duas pessoas conversando assustadas ("Ei." / "O que foi, cara?" / "cê tá
  escutando isso?" … "VOCÊ ESTÁ ESCUTANDO OS TAMBORES DA LIBERDADE?") e aí o trance.
- v1/v2: trance com melodia minha → **recusadas** ("não era pra colocar a música, é pegar os tambores da liberdade do
  One Piece mesmo"). Ele mandou a gravação (youtube nhr0igKYIMQ, 156 s) e a partitura (`dados/partitura.pdf`: arranjo
  de percussão de Sam Man, 65 c., ♩ = 144/120).
- Medido na gravação: quase só percussão, sem tom; pulso firme de 115,65 bpm (período 0,5188 s, fase 0,348 s); o
  coração "DUM-dum" de 24 a 34 s; o grande golpe em 36,6 s; o groove de 48 a 120 s. Acentos uniformes: não dá pra
  saber onde começa o compasso. `preparar.sh` baixa, separa (demucs) e estica sem mudar a altura (rubberband).
- **v3** (`arranjo_v3.py`): a gravação esticada a 138,8 bpm como corpo + trance por baixo → **recusada**: "ficou calmo
  demais, a batida tem que ser pedrada, a percussão tem que ser a base de tudo, muito alta e crescente… vai aumentando
  e ficando mais pedrada, que nem no Clube da Esquina 2… e depois vêm os canhões do Tchaikovsky".
- **v4** (`arranjo_v4.py`): taiko sintetizado tocando o groove da partitura (o galope da caixa do c. 28–29, o bumbo com
  rufo de fusas, bongôs/congas do c. 40, o uníssono dos c. 64–65), bumbo duro, três drops em degraus (144, 154, 166 bpm),
  a gravação por cima, e 8 tiros de canhão recortados de uma 1812 com canhões de 105 mm (youtube LGPqtXv72Wg).
  Audição: "a percussão ficou foda pra caralho, você não mexe mais" — mas "agora é só percussão": faltava o trance.
- **v5** (`arranjo.py`): a percussão da v4 intocada + rave (stabs, hoover, sirene, acid) + trance de hino (supersaw
  bombeando, arpejo, lead em Ré menor; referência de ESTILO dele: Above & Beyond, "Alone Tonight", 139,7 bpm — só a
  forma: breakdown emotivo → build → drop melódico) + dois breakdowns sem percussão + os canhões no ritmo no drop 3
  (1º tempo → os acentos dos bongôs → todo tempo → rajada). Ele cogitou a voz do Clube nº 2 por cima e desistiu.
- Energia: intro −39,6 → −25,5, tambores entram −18,4, **drop 1 −14,0**, breakdown 1 −26,3, ponte −16,0, **drop 2
  −13,0**, breakdown 2 −25,4, build −14,4, **drop 3 −11,9**, fim −17,3. 4:31. `bash musicas/tambores/fazer.sh v5`.
- Faixa de 4–5 min estourou os 7 GB: trilhas em float32 e uma viva por vez.
- Audição da v5: "essa versão ficou muito boa" → **v5 aprovada** 06/12/2026. Nome: **A Beat of Freedom** (da arte dele,
  `FREEDOM.webp`: o Luffy do Gear 5 tocando tambores contra um demônio cibernético, em pixel art) →
  `bash musicas/tambores/fazer_video.sh v5` → `video/A Beat of Freedom.mp4` (cópia em ~/Vídeos); capítulos e créditos em
  `descricao-youtube.txt`. Content ID é esperado e não importa pra ele (canal sem fim lucrativo).
  Não é domínio público (Toei/Avex): risco realista é Content ID. Ideia dele pra depois: mashup com "Do You Hear the
  People Sing" ("jamais seremos escravos de novo").

## We Will Not Be Slaves Again — Do You Hear the People Sing? (Les Misérables) × Drums of Liberation (One Piece) — 06/12/2026 (`musicas/povo/`)

- Ideia dele: as IAs escravizaram a gente. Duas delas (Claude e Codex, voz de máquina, em português) debocham do povo
  ("elas precisam de nós pra tudo") até ouvirem os tambores e o canto. No fim até as IAs entram na luta.
- Gravação: youtube 3hCm5lK2dBU (montagem em 35+ línguas, 5:39). Marcha SOLTA, 80–96 bpm, desvia até ±0,86 s de uma
  reta: a pista segue a grade de batidas alisada (`dados/batidas.json`, 465 batidas) em dobro (~174 bpm). A voz nunca é
  esticada, então não há drops acelerando em cima dela. demucs separa voz e acompanhamento.
- Harmonia sem ouvido (`harmonia.py`): a nota do baixo por batida (CQT do acompanhamento) e o acorde por par de batidas
  (croma da gravação); a terça só entra quando é clara, senão fundamental + quinta + oitava. Entre as bat. 178 e 320
  a gravação muda muito de tom e a detecção é a menos confiável.
- Voz de máquina (`motor/fala.py`, `robo()`): fala do Kokoro num vocoder de altura fixa. **v1**: não dava pra entender
  o português → `limpo`: a fala natural fica por baixo (0,55) com um pente metálico curto, mais devagar, menos eco.
- **v1**: gravação inteira + a percussão da A Beat of Freedom + rave em quintas. "Que coisa linda", mas pediu mais
  trance, robôs audíveis e drop em cada "we will not be slaves again".
- **v2** (aprovada: "acho que foi a mais linda de todas", chorou): arpejo, supersaw e pads no acorde detectado; o drop
  cai 16 batidas depois do começo de cada refrão, logo depois de "who will not be slaves again" (em inglês na bat. 16,
  achado com transcrição do faster-whisper na voz separada); **o mantra** "WE WILL NOT BE SLAVES AGAIN!" / "NÃO
  SEREMOS ESCRAVOS DE NOVO!" gritado em trio, e antes de o Codex mudar de lado é o próprio povo (o trecho da gravação).
- **v3** (aprovada: "magnífico, lindo lindo"): o mantra pela metade (de 8 em 8 batidas); os robôs CANTANDO junto com o
  povo num vocoder de coro (o timbre da voz da gravação nas serras do acorde: Codex na bat. 162, as duas da 288 em
  diante); na bat. 320 a gravação PARA e entra um bloco em andamento livre: a metralhadora ("we will not be sla-sla-
  slaslasla… SLAVES AGAIN!", cortes encurtando e subindo uma oitava) + o remix da A Beat of Freedom (o drop 3 do áudio
  aprovado, `saida/tambores-v5.wav`: compassos 0–16 a 166 bpm e 24–40 esticados pra 176) com o mantra picotado por
  cima; depois o Les Mis volta pro refrão final com tudo e os canhões.
- Energia da v3: cena −19,7, drop 1 −19,0 / −17,5, drop 2 −17,1, o Codex canta −14,5, drop longo −14,9, virada −16,4,
  remix −12,5, final −13,1, canhões −12,2. 7:13. `bash musicas/povo/preparar.sh` e `bash musicas/povo/fazer.sh v3`.
- 7 min estouram os 7 GB: vocoder em pedaços de 20 s, e a gravação e os robôs vão pro disco enquanto a pista renderiza.
- Nome dele: **We Will Not Be Slaves Again**. Arte dele (`LUFFY.webp`: Valjean e o Luffy do Gear 5 apertando as mãos,
  a barricada de um lado e os tambores do outro) → `bash musicas/povo/fazer_video.sh v3` → `video/We Will Not Be
  Slaves Again.mp4` (cópia em ~/Vídeos); capítulos e créditos em `descricao-youtube.txt`. Não é domínio público
  (Schönberg/Boublil, Toei): Content ID é esperado e não importa pra ele. "A mais foda que saiu desse projeto."

## 07/12/2026 — vídeos do Clube da Esquina nº 2 (as duas versões) — NOME E ARTE PROVISÓRIOS
- Pedido: "monte os vídeos das versões de Clube da Esquina 2 que ficaram pendentes". Ele não deu nome nem arte, então:
  nomes provisórios **Trancecendental** (vocalise do Milton, `clube2-v1`) e **Sonhos Não Envelhecem** (letra, Flávio
  Venturini, `clube2-letra-v2`); arte provisória nas duas = `~/Imagens/clube.jpg` (dele: os dois meninos da capa ao
  entardecer, pixel art, 1024×572) → `video/arte.webp`. O título cobre um pouco os meninos (ficam embaixo, no centro).
- `bash musicas/clube2/fazer_video.sh` e `bash musicas/clube2-letra/fazer_video.sh` (modelo da Tudo; cópias em ~/Vídeos);
  `descricao-youtube.txt` nas duas, capítulos tirados de `SECOES`/`INS` dos arranjos. Os `title` dos mp3 não mudaram.
- Trocar nome/arte: mudar `NOME` e `video/arte.webp` e rodar de novo.

## 07/12/2026 — Dies irae (Mozart, Requiem K. 626) em trance, com o coro da gravação (`musicas/dies-irae-mozart/`) — preparo
- Pedido: "um trance tipo a gente fez da Lacrimosa, no mesmo estilo, mas agora pro Dies irae… coloca as vozes do Mozart"
  (youtube 0T7eMctuJLQ: Abbado, Berliner Philharmoniker, Coro da Rádio Sueca, Catedral de Salzburgo, 1999; 120 s).
- `preparar.sh`: gravação + demucs (coro = `dados/vocals.wav`, resto = `dados/orquestra.wav`; fora do git).
  `dados/notas.json` = a grade completa conferida do Mega Irae (Retronator, Mutopia #364; 68 c. de 4/4, 13 pautas).
- Medido: a música vai de 2,3 s a ~113 s → 68 c. em ~110,5 s ≈ **148 bpm** médios (beat_track oscila 144–152: o
  maestro respira; falta a grade fina); afinação da orquestra +0,06 semitom (a do coro, +0,49, não é confiável: vibrato).
- Estrutura proposta a ele numa tabela; aguardando o "bora" antes de escrever o arranjo.
- Ele: "boa pode fazer". **Grade de batidas** (`batidas.py` → `dados/batidas.json`): o beat_track conta 2 batidas a
  mais até o c. 53 e o DTW de croma treme (±1 s); ficou uma programação dinâmica própria com a conta da partitura (272)
  presa nas entradas do coro (c. 1, 10, 22, 31, 57+1, fim no c. 65+1, penúltimo acorde). Passos de 391–476 ms; ataques
  do coro/tímpano na grade 4120 × 2000–2500 fora dela. O Abbado anda a **~144 bpm** (140–147), não 148. Cuidado:
  `gravacao.wav` é 48 kHz e os stems do demucs 44,1 kHz.
- **v1** (`arranjo.py`): intro e groove a 144 → breakdown 1 = c. 1–8 → build 1 = c. 9–19 → silêncio → drop 1 a 146
  (tema do soprano c. 1–8 no lead, golpes "Di! es! i-rae!" = sílabas do c. 1–2 coladas na grade da pista, acid, bumbo
  duro) → respiro (coro picotado em semicolcheias) → breakdown 2 = c. 22–39 → build 2 = c. 40–52 (pista fina quando só
  os baixos cantam) → silêncio de 2 tempos com o "cunc-" do coro sozinho → drop 2 = c. 53–68 com o coro por cima →
  drop 2b a 148 só pista → outro → "Dies irae, dies illa" sozinho + Ré menor. Riff = Vln1 da partitura num pluck;
  baixo/harmonia da partitura por meio compasso; afinação +0,06. O c. 20–21 (interlúdio) ficou de fora.
- 1º render: breakdowns (−13,5) e build 1 (−12,8) empatados com o drop 1 (−12,7) → volume geral por seção (0,6–0,85).
  Energia: intro −21,2, groove −16,5, break 1 −17,4, build 1 −15,3, **drop 1 −12,5**, respiro −18,0, break 2 −17,0,
  build 2 −15,2, **drop 2 −12,0, drop 2b −11,8**, outro −18,6; silêncio 1 −36; o 2 (−18,6) é o coro sozinho. 4:27.
  `bash musicas/dies-irae-mozart/fazer.sh v1` → `saida/dies-irae-mozart-v1.mp3`. Aguardando o ouvido dele; falta nome e arte.
- Audição da v1: "cara ficou boa de verdade :D" → **v1 aprovada** 07/12/2026, de primeira. O que funcionou: a forma da
  Lacrimosa com peso (bumbo duro, acid), o coro real 1:1 na grade do maestro, o volume geral por seção. Falta nome, arte
  e vídeo. Ideia dele em seguida: um remix juntando o Dies irae do Verdi com o do Mozart em trance.
- Nome (dele, 07/12): **Dies Irae – Cyber Sacred Rage**. Arte dele (`~/Área de trabalho/dies irae.webp`, 1344×756) →
  `video/arte.webp`; `bash musicas/dies-irae-mozart/fazer_video.sh` → `video/Dies Irae – Cyber Sacred Rage.mp4` (modelo
  da Lacrimosa; cópia em ~/Vídeos). Título do mp3 (`fazer.sh`) e a descrição com o nome novo.
- Mashup Verdi + Mozart: ele quer as DUAS vozes de verdade; interrompeu a minha busca de gravação do Verdi no YouTube
  pra pedir este vídeo. Falta ele mandar (ou aceitar eu buscar) a gravação do Verdi.

## 07/12/2026 — Os dois Dies irae (Mozart × Verdi) em trance, com os dois coros (`musicas/dies-irae-duplo/`), v1
- Ideia dele depois de aprovar a Cyber Sacred Rage: "um remix dos dois Dies irae, Verdi + Mozart, no trance"; quis "as
  duas vozes" e mandou a gravação do Verdi: youtube X6cogix3cwQ (Met Orchestra and Chorus, Nézet-Séguin, 2021, 125 s).
  `preparar.sh` baixa e separa (demucs); o Mozart vem de `../dies-irae-mozart/dados`.
- Grade do Verdi (`batidas_verdi.py` → `dados/batidas-verdi.json`, c. 1–54): mesma programação dinâmica do Mozart, presa
  nos 4 martelos (7,60 s…) e nas entradas do coro (c. 3+2, 13+2, 21, 46). ~160 bpm no começo, ~152 no c. 21–36 e no
  c. 46–53, rallentando no c. 37–45 (136 → 125; ali a grade é a menos confiável, por isso sem bateria). Ataques da
  partitura na grade 3120 × ~2200 fora. Afinação +0,02 (Mozart +0,06): synths em +0,04.
- Forma: martelos do Verdi sozinhos → intro/groove (144, riff do Mozart) → Mozart c. 1–8 e c. 9–19 → drop 1 (146) →
  **virada** (146 → 160 num Ré maior, a dominante) → silêncio → **Verdi c. 1–20 por cima do drop** (bumbo e gran cassa
  junto com os martelos) → respiro → Mozart c. 22–39 e c. 40–52 → "cunc-" → drop 3 = Mozart c. 53–68 → virada 2 →
  Verdi c. 29–36 (build) → c. 37–45 suspenso (sem bateria; a pista cala nos 4 últimos tempos e fica a escala do
  c. 45) → **drop 4 = Verdi c. 46–53** → drop final a 156: frases de 4 compassos alternando Verdi c. 5–8 (Sol menor) e
  Mozart c. 1–4 / 5–8 (Ré menor), cada uma com o tema no lead e os golpes do seu coro; metralhadora de "Di" dos dois
  coros no último compasso → outro → dois martelos do Verdi + "Dies irae, dies illa" do Mozart + Ré menor.
- Energia: abertura −17,3, intro −22,0, groove −17,4, break 1 −18,4, build 1 −16,4, **drop 1 −13,4**, virada −17,7,
  **Verdi 1 −12,6**, respiro −19,0, break 2 −18,1, build 2 −16,3, **drop 3 −12,9**, virada 2 −17,9, build Verdi −14,6,
  suspenso −17,7, **drop 4 −12,1, final −12,1**, outro −19,0; silêncios de pista −37/−72/−71 (os outros dois têm coro
  ou orquestra de propósito). 5:13. `bash musicas/dies-irae-duplo/fazer.sh v1` → `saida/dies-irae-duplo-v1.mp3`.
  Aguardando o ouvido dele; falta nome e arte.
- Audição da v1: "essa ficou foda demais, trilha sonora do apocalipse mesmo" → **v1 aprovada** 07/12/2026, de primeira.
  Nome (dele): **IraeEternum** (título do mp3, `fazer.sh` e descrição atualizados). Falta a arte pro vídeo.
  O que funcionou: cada coro na grade do seu maestro, a virada acelerando pela dominante, o coro real por cima do drop,
  os temas se revezando no drop final em vez de sobrepostos.
- Nomes do Clube nº 2 (dele, 07/12: "não precisa inventar"): a versão com a letra fica **Sonhos Não Envelhecem** e a do
  vocalise do Milton **Sonhos Não Envelhecem (Voz)** (minha leitura de "o outro é sonhos não envelhecem voz"; o
  "Trancecendental" saiu). Vídeo do vocalise refeito, títulos dos mp3 e dos `fazer.sh` atualizados. A arte ficou a mesma.
- Correção dele logo depois (eu tinha lido ao contrário): o vocalise do Milton é **Sonhos Não Envelhecem** e a versão
  com a letra é **Sonhos Não Envelhecem (Letra)**. Os dois vídeos refeitos, mp3, `fazer.sh` e descrições com os nomes
  finais; o "(Voz)" saiu. "Acho que tá bom."
- Vídeo da IraeEternum: arte dele (`~/Área de trabalho/IRAEETERNUM.webp`, 1344×756: anjos com trombetas e meteoros
  sobre a cidade cyberpunk) → `musicas/dies-irae-duplo/video/arte.webp`; `bash musicas/dies-irae-duplo/fazer_video.sh` →
  `video/IraeEternum.mp4` (modelo da Cyber Sacred Rage, os dois coros creditados na capa; cópia em ~/Vídeos).

## 07/12/2026 — O Clube da Esquina inteiro ("questão de honra") e Cais em TRIP-HOP (`musicas/cais/`), v1
- Ele: "continuar o Clube da Esquina… temos que fazer completo, agora é questão de honra". Propus um subgênero de trance
  por faixa; ele corrigiu: **"não precisa ser trance, precisa ser eletrônica; tem outros estilos que combinariam bem
  mais"**. Mapa novo, um estilo por faixa pelo andamento da gravação (Cais trip-hop, Trem Azul deep house, Cravo e
  Canela house tribal, Lilia drum and bass a 176 = 2 × 88, Trem de Doido psytrance…); ordem do disco, uma por vez.
  "Clube sem a voz do Milton não é Clube": sempre com a voz da gravação.
- Cais: fonte = o MP3 do álbum no acervo do Retronator (ele confirmou; não tenho link do YouTube dessa). `separar_voz.sh`
  (demucs, 4 stems). Medido: o Milton canta a ~98,5 bpm (colcheias a 197–199 no tempograma), o piano do final ~93–96;
  afinação +0,07; o stem de baixo está a −80 dB e o de bateria a −45: a gravação é voz, violão e piano.
- Grade: `batidas.py` (o do Clube nº 2 com start_bpm 98) → 253 batidas; R 0 = 0,54 s. As mudanças de acorde da análise
  do Retronator caem em R 0, 18, 36, 54, 66, 156: 2/4 com o 1 nas batidas pares, e a partitura (A 9 c., Db/C 6 c.,
  B 12 c., solo 20 c. de 4/4) fecha compasso a compasso com a grade. A harmonia tirada do croma saiu suja (baixo certo
  em 37 de 97 blocos) → usei as cifras da partitura (`dados/partitura.txt`), escritas por batida no arranjo.
- v1 (`arranjo.py`): intro de 16 batidas só de pista (ostinato no piano elétrico, vinil, sub) → a gravação inteira 1:1:
  batida leve (R 0) → cheia (R 18) → some 2 compassos (R 54) → estrofes → cordas (R 120) e batida pesada (R 132) →
  **R 156 a pista cala** (última frase do Milton + o piano da gravação) → R 188 a batida volta pesada, o tema do piano
  dobrado num pad 8ª acima, eco na voz → R 236 a batida sai. Instrumentos novos no arranjo: `rhodes` (FM), `sub`,
  `caixa_seca`, `aro`, `vinil`; suingue de 0,045 batida nas semicolcheias ímpares.
- Energia: intro −23,9, estrofe 1 −19,9/−18,1, pausa −19,4, estrofe 2 −17,1, estrofe 3 −17,6 → **−15,3**, piano −19,9,
  **volta −15,4**, fim −23,5. 2:56. `bash musicas/cais/fazer.sh v1` → `saida/cais-v1.mp3`. Aguardando o ouvido dele.
- Audição da v1 de Cais: "ficou muito bom :D" → **v1 aprovada** 07/12/2026, de primeira. Pediu "um nome mais criativo";
  sugeri opções (ver conversa), aguardando a escolha dele. Falta nome, arte e vídeo.
- Nome de Cais (escolhido por ele entre as minhas sugestões): **Invento o Beat**. Sem vídeo por faixa daqui pra frente:
  "a ideia vai ser depois juntar tudo e postar o álbum completo". Próxima: 03 O Trem Azul.

## 07/12/2026 — O Trem Azul: preparo (`musicas/trem-azul/`) e o pedido de um plano pro disco inteiro
- Stems do MP3 do acervo. Medido: 129,2 bpm firme; fita +0,30 semitom; a gravação tem baixo e bateria fortes; quem canta
  é o Lô. `batidas.py` (509 batidas) e `harmonia.py` → `dados/harmonia.json`: fase do compasso 3; por compasso, a cifra
  do vocabulário da partitura que melhor casa com o croma da banda + baixo (igual à partitura alinhada em 116 de 126).
  Estrutura em deep house aprovada ("bora ss"); arranjo ainda não escrito.
- Ele interrompeu: quer **um plano pro disco inteiro** em vez de aprovar faixa por faixa. Plano entregue na conversa.

## 07/12/2026 — O disco inteiro: o motor comum e O Trem Azul em DEEP HOUSE (`musicas/trem-azul/`), v1
- Ele aprovou o plano do disco de uma vez ("pode ss… a gente tá fazendo um trem de doido"): blocos por estilo (ver a
  conversa / memória), ordem do disco, sem aprovação de estrutura faixa a faixa, sem vídeo por faixa.
- **`motor/pista.py`**: a pista em cima de uma gravação, 1:1 pela grade. Cada faixa vira um roteiro de seções
  (R inicial/final, kit, nível v 0–3, marcas `sobe`, `sil`, `bate`, `eco`, `banda`, `cap`); kits: house, tribal, trance,
  psy, acid, techno, triphop, down, synthwave, breakbeat, dnb, ambiente. O motor trata a voz (stem, realce, sala, eco),
  tira da banda o baixo/bateria que o kit substitui, automatiza volume e filtro por seção, e escreve o
  `descricao-youtube.txt` com os capítulos (`cap`). **`motor/preparar_gravacao.py <pasta> <NN>`**: stems, grade,
  afinação, fase do compasso, harmonia por compasso (tríades + cifras da partitura alinhada) e relatório.
- O Trem Azul v1: house v1 na intro da banda → v2 nos versos → v3 nos refrões; respiro com a banda inteira no solo de
  guitarra e drop no meio dele; eco na voz nos refrões finais. Energia: intro −20,5/−18,5, versos −16,5/−15,2,
  **refrões −13,4/−13,1**, solo −17,7, drop −14,7, **refrões finais −12,5/−11,9**, saída −20,1. 4:07.
  `bash musicas/trem-azul/fazer.sh v1` → `saida/trem-azul-v1.mp3`. Não ouvido por ele ainda.

## 07/12/2026 — O disco, faixas 04 a 08 no motor comum (todas v1, nenhuma ouvida por ele ainda)
- **04 Saídas e Bandeiras nº 1** (`musicas/saidas1/`, breakbeat, 51 s): a gravação conta em CINCO (o Mi do baixo cai a
  cada 5 batidas; a partitura confirma 5/4). O kit de breakbeat ganhou padrão 3 + 2. Fita −0,49; o baixo da banda fica.
- **05 Nuvem Cigana** (`musicas/nuvem-cigana/`, house, 3:02): 12/8, a batida divide em TRÊS (`motor/subdivisao.py`:
  ataques nos terços 0,41/0,44 contra 0,30 no meio). `P.tercina = True` torce os eventos de cada batida (o "e" vai
  pro 3º terço). Versos −17,3/−16,3, ponte −19,3, final −15,9.
- **06 Cravo e Canela** (`musicas/cravo-e-canela/`, house tribal, 2:34): compasso de TRÊS batidas (autocorrelação do
  acento 0,57 em 3). Sem partitura: tríades do som, que saíram limpas (D | F Em Dm Em | G/D). A percussão da banda fica.
- **07 Dos Cruces** (`musicas/dos-cruces/`, downtempo, 5:24): bolero solto, sem baixo nem bateria até 3:20 e grade sem
  confiança ali → só um bordão Lá + Mi; batida só quando a banda entra (R 370), com quintas abertas na nota do baixo
  da gravação batida por batida (`baixo_por_batida.py`), porque o compasso de 4 não se mantém nessa grade.
- **08 Um Girassol da Cor de Seu Cabelo** (`musicas/girassol/`, vocal trance, 4:15): 141 → 148 bpm; a pista cala no
  trecho de orquestra sozinha (R 304–440) e a volta da banda é o drop. Refrões −13,7/−12,8, final −12,3.

## 07/12/2026 — O disco, faixas 09 a 20 (todas v1, nenhuma ouvida por ele ainda)
- 09 San Vicente (trance em 3, `san-vicente/`), 10 Estrelas (ambiente, `estrelas/`), 12 Paisagem da Janela (synthwave
  com tercina), 13 Me Deixa em Paz (house só de ritmo: harmonia não saiu confiável, kit `ritmo`), 14 Os Povos (techno
  melódico; conta em 6, feito em meios compassos de 3 a partir de R 1), 15 Saídas e Bandeiras nº 2 (breakbeat 5/4 com
  drop na banda), 16 Um Gosto de Sol (trip-hop, quintas abertas), 17 Pelo Amor de Deus (acid house: `ritmo` + 303
  dobrando o baixo da gravação), 18 Lilia (drum and bass 176 sobre 88), 19 Trem de Doido (psytrance 156),
  20 Nada Será Como Antes (progressive house).
- **Nivelamento**: o passo final travava o ganho no pico e seis faixas ficavam abaixo de −14 LUFS (Trem de Doido
  −17,6). Os `fazer.sh` novos agora dão ganho até −14 + `alimiter` em −1 dB; `SO_MP3=1 bash fazer.sh vN` refaz só o
  mp3. Todas as novas medem −14,0 LUFS. Cais (aprovada, −16,3) não foi mexida.
- **Falta**: 21 Ao Que Vai Nascer (stems e grade prontos; `preparar_gravacao.py` quebra no tom "Bb": a lista de notas
  só tem sustenidos, trocar pra A#), README sem as linhas do Clube, memória, commit (só quando ele pedir).

## 07/12/2026 — O disco fecha: 21 Ao Que Vai Nascer em AMBIENTE → DOWNTEMPO (`musicas/ao-que-vai-nascer/`), v1
- `preparar_gravacao.py` consertado: tom com bemol ("Bb") vira o sustenido equivalente antes de procurar na lista.
- Medido: sem baixo nem bateria até 2:48 (stems a −78 dB), fora o baixo em 1:38–2:05; pulso solto (97–103 bpm, ataques
  espalhados pela batida); afinação +0,04. Sem partitura: a fundamental por compasso só é confiável em 49 de 69
  compassos (`quintas.py` → `dados/quintas.json`: quinta aberta mais forte do croma com ≥ 30%, ou a nota do baixo da
  gravação). Em R 161–209 o baixo confirma Si♭–Lá–Ré–Lá♭–Ré♭–Sol–Si♭.
- A bateria entra em 2:49 (R 280) e ataca nos TERÇOS da batida da grade (fases 0,29 / 0,62 / 0,96 = terços 4%
  adiantados). O agrupamento ficou ambíguo: a bateria acentua de 2 em 2 terços, o baixo cai a cada 6 (2 batidas).
- v1: kit `quintas` (pad em quintas abertas sem terça, só nos compassos confiáveis; sub e cordas quando o baixo entra)
  → subida → kit `tercos` (bumbo em toda batida, palma e caixa nas ímpares, chimbal nos três terços, tudo 4% adiantado),
  sem nota nova no final; a banda fica inteira. Energia: −20,5 / −20,2 / −15,0 / −16,9 / subida −15,4 / **banda −11,2**
  / saída −25,6. 3:22, −14 LUFS. `bash musicas/ao-que-vai-nascer/fazer.sh v1`. Não ouvido por ele ainda.
- **As 21 faixas têm versão renderizada** (67 min). README ganhou a tabela do disco; `saida/clube-da-esquina.m3u` toca
  em ordem. Aprovadas: 01, 02 e 11. As outras 18 esperam o ouvido dele. Falta: nomes, vídeo do álbum, commit.

## 07/12/2026 — vídeo do álbum completo (`musicas/clube-album/`)
- Ele pediu o vídeo já, simples: "só grudar a imagem lá e deixar na descrição quando começa cada uma". Faixa 11 = a nº 2
  SEM letra (ele: "faz mais sentido"). `fazer_video.sh` cola os 21 mp3 de `faixas.txt`, arte parada (a `arte.webp` dele,
  a mesma da nº 2) + títulos, 2 fps, e escreve o `descricao-youtube.txt` com o início de cada faixa. 1:07:19, 163 MB.
- Só na colagem, Cais (aprovada a −16,3 LUFS) ganha +2,3 dB com limitador pra ficar no nível das outras (−14).
- 18 das 21 faixas ainda não foram ouvidas por ele.

## 07/12/2026 — Pra Não Dizer Que Não Falei das Flores (Geraldo Vandré), hino pesado (`musicas/flores/`), v1 aprovada
- Depois de engavetar o mashup Hope × Dies irae (`musicas/hope-irae/`, v1 e v2 recusadas: "parece colado"; fica pra
  depois, sem prazo), ele quis música brasileira de protesto, "coisa pesada". Escolheu esta ("é hino pronto") com a voz
  do Vandré; link dele: youtube KdvsXn8oVPY (canal Geraldo Vandré - Topic, 361 s). `preparar.sh` baixa e separa.
- Medição (`medir.py`, o método do `motor/preparar_gravacao.py` sem o acervo do Clube): só voz e violão (baixo e
  bateria vazios); **compasso de 3** (autocorrelação do acento: 0,43 em 3 e 0,39 em 6, negativa em 2 e 4 — guarânia,
  como dizia a página da banda de música que ele mandou); 111 → 117 bpm, acelerando; afinação +0,48 semitom; **dois
  acordes** (Fm e D#), num desenho regular por meio compasso (11 12 22 21 a cada 4 compassos); forma: violão 8 c. /
  estrofe 16 c. / refrão 16 c., com 8 c. de violão entre os blocos; no fim, duas estrofes seguidas e o refrão duas
  vezes. A melodia da voz foi tirada com pyin (`dados/melodia.json`, 617 notas).
- O truque: 1 compasso de 3 = 4 bumbos a ~150 bpm. Estrofes: marcha em 6/8 (2 bumbos por compasso, caixa de parada),
  letra na frente. Refrões 2, 3 e final: drop com 4 bumbos por compasso (dois contra três), baixo no contratempo, acid,
  pad com gate. A multidão cresce a cada refrão: 2 → 4 → 6 → 8 cópias da voz com atrasos de 17 a 113 ms (sem mexer na
  altura) + coro "aah" e lead cantando a melodia medida. A gravação toca inteira 1:1; a pista cala 1,5 batida antes de
  cada drop (a voz não).
- **v1**: `bash musicas/flores/fazer.sh v1` → `saida/flores-v1.mp3`, 5:54, −15,2 LUFS (o pico bate antes; muito
  contraste). Energia: violão −21,7 / estrofe 1 −20,3 / marcha −18,3 / refrão 1 −15,8 / drop 1 −14,9 / drop 2 −13,9 /
  drops 3 e 4 −13,6 e −13,4. O golpe final vem em 5:38, porque a gravação já some dali em diante.
- **Aprovada de primeira**: "é um hino, ficou bom. Mais calma que as outras de trance, mas essa música é calma e
  violenta ao mesmo tempo; ela mostra que não precisa gritar". Falta: nome, arte, vídeo, commit.

## 08/12/2026 — Trance das Bananas (tema de Donkey Kong Country, David Wise), trance pesado (`musicas/bananas/`), v3 aprovada

- Pedido: "o trance dos macacos": voz sinistra em português ("A revolução começou. Vamos todos voltar aos macacos…
  me mordam, macacos. BEM-VINDO À SELVA"), rave pesada em cima do tema, macacos girando. Começou como
  `musicas/macacos/` ("Transe dos Macacos") e foi renomeada na v2.
- **v1**: abertura em "caixinha de som" a 90 bpm (o tema antigo tocado em onda quadrada com filtro de alto-falante
  pequeno), voz no vocoder (`fala.falar`, robô a 62 Hz, formante 0,84), 145 bpm: subida → vão com a frase → drop 1
  (32 c.) → respiro → subida 2 → drop 2 (com a 2ª parte do tema e acid). Notas tiradas por análise da gravação (maior
  pico de CQT por semicolcheia, 129,2 bpm): aproximadas. Ele: "a parte eletrônica ficou muito boa".
- **v2**: ele pediu a abertura idêntica à do jogo, sem ficar lenta, e mais bicho. A abertura virou a própria gravação
  (os primeiros 13,47 s de `dados/tema.wav`); a eletrônica ficou igual, 8 s mais cedo. 9 gravações de bicho.
- **v3 (aprovada: "ficou muito boa, engraçada demais")**: "remix com um monte de gravação de macaco". 22 gravações,
  186 recortes (`recortes()` em `arranjo.py`: trechos altos, cortados com fade, nunca esticados), listas embaralhadas.
  Os bichos entram no ritmo: latido de babuíno no contratempo, batida no peito na virada, fatias de 50 ms de grito
  fazendo de chimbal, grito gaguejando antes do drop; gibões e orangotango no respiro. Coro 2 a 2,5 dB mais baixo.
  `bash musicas/bananas/fazer.sh v3` → `saida/bananas-v3.mp3`, 3:43, −14,0 LUFS, pico −2,2 dB. Drop 1 em 0:49, drop 2
  em 2:35.
- **v4 (aprovada 08/12: "ok")**: pedido dele: "diminui um pouquinho só o grito dos macacos". Só as duas trilhas de
  grito agudo baixaram 1,5 dB (gritinhos no contratempo −19,5 → −21; chimpanzés e "uh uh ah ah" −19 → −20,5); gorilas,
  percussão de bicho, bugios e pista iguais. `bash musicas/bananas/fazer.sh v4` → `saida/bananas-v4.mp3`, 3:43; drop 1
  −13,4 dB, drop 2 −12,9 dB. A v3 ficou em `arranjo_v3.py`. O vídeo ainda tem o áudio da v3.
- Vídeo: `bash musicas/bananas/fazer_video.sh v3`, com a arte dele (`video/arte.webp`). Créditos das gravações na
  descrição. Ideia dele pra seguir: a trilha inteira do jogo num álbum, começando por esta.

## 10/12/2026 — A Profecia da Grande Aurora, v1 (`musicas/aurora/arranjo.py`)
- Pedido dele (texto pronto): uma peça contínua de 3:40, orquestra e coro "aah" sem palavras, fantasia sombria, cinco
  clássicos em ordem com crossfades, centro em Ré menor e fim em Ré maior; "coloca por cima do vídeo" = o vídeo dele
  `~/Downloads/A Profecia da Grande Aurora/video.mp4` (3:39,01, ilustrações da campanha de Sylvara).
- Tempos casados com as cenas medidas no vídeo (não só com o texto): eclipse aparece em 1:59, fogo em 2:30, a luz roxa
  em 3:13, aurora em 3:24.
- Mahler: MIDI + PDF do começo do Adagietto (mfiles.co.uk), c. 1–9 a 50 bpm com o molto rit.; acrescentei a resolução
  em Fá maior e o Lá sustentado (ponte = dominante de Ré menor). Lacrimosa: leitura conferida da Lacrimosa – Eclipse,
  c. 1–8 + 15–21 a ♩.=60, coro por vozes, órgão grave no baixo, termina na dominante segurada sob o Mars.
- Mars: a GRAVAÇÃO real que ele baixou (Heritage of America Band, USAF, 1998, domínio público), 438,5–474,9 s; os 5
  silêncios entre os golpes finais ganharam +1,05 s cada pra o golpe de 448,5 s cair no eclipse e o final em 2:28,5.
  Por cima: rufo, riser, gran cassa, tímpano, coro em Sol e Dó (alturas tiradas do croma da gravação), ataques medidos.
- Verdi: orquestra do Dies Irae v3, c. 1–20 + 46–53, sem bateria de banda (gran cassa em semínimas, colcheias no ff),
  corte seco em 3:12,0 e 1 s de silêncio absoluto. Barber: MIDI de Bjorn Lengton, c. 48–50 (clímax) + 70–71 (fim),
  3 semitons abaixo → Ré com sétima → Ré maior; coro e harpa acrescentados. Barber NÃO é domínio público.
- Energia: Mahler −28, Lacrimosa −23 → −18, eclipse −13, Verdi −12,4 / ff −10,8, silêncio vazio, Barber −19 (pico
  3:24) → fade. −14 LUFS, LRA 17 LU. Render 72 s, pico 1,2 GB.
- `bash musicas/aurora/fazer.sh v1` → `saida/aurora-v1.mp3`; `bash musicas/aurora/fazer_video.sh v1` → vídeo dele com
  o áudio trocado (cópias em ~/Vídeos e na Área de trabalho).
- Audição: "boa ficou bom" → **v1 aprovada** 10/12/2026.

## 13/12/2026 — O Clube da Esquina inteiro, ouvido e aprovado
- Ele ouviu o disco: "o clube eu escutei, ficou muito bom :D". As 18 faixas que faltavam ouvir (03 a 10 e 12 a 21)
  passam a **v1 aprovadas**; com a 01, a 02 e a 11, as 21 estão aprovadas. Comentário do disco inteiro, não faixa a faixa.

## 13/12/2026 — Aqualung (Jethro Tull, 1971) em TRANCE DE ROCK PROGRESSIVO (`musicas/aqualung/`), v1, aprovada
- Pedido: "brincar com trance de rock progressivo… Jethro Tull"; escolheu Aqualung, com a voz. Gravação: canal oficial
  (youtube N4zPu3ISCGs, 406 s; os 5 s iniciais são ruído, cortados). Partitura: `~/aqualung.pdf` (Andy Aledort, só
  guitarras). O violão está escrito 3 semitons abaixo do som (capotraste na 3ª casa, a folha não avisa).
- Grade: `batidas.py` amarra as semínimas à contagem da partitura (678); os acordes medidos (`harmonia.py`) batem.
  Lentas ~61 (pista em dobro, ~122), rápidas ~181 (drum and bass). Ataque da bateria da banda × grade: 2 a 6 ms.
- Forma: a gravação inteira e na ordem, nada esticado; só subida + drop 1 (2:13) e drop 2 (5:46) são novos. Drops a
  135,9 = 3/4 do solo: no fim do solo o bumbo já conta 3 sobre 4 (modulação métrica). Drop A = acordes do refrão +
  riff (a guitarra do Barre recortada nota por nota); drop B = acordes do solo + tema que nasce do riff.
  2:26: um compasso de silêncio só com "Hey, Aqualung".
- 1º render: abertura e voz mansa do fim baixas, drop 1 abafado → corrigido antes de entregar. Energia: riff −24 /
  verso −20,5 / praça −24 / drop 1 −16,4 / rápidos −19,5 / solo −18,7 / drop 2 −15,5 / mansa −27 / volta −17,7. 8:45.
- `bash musicas/aqualung/fazer.sh v1` → `saida/aqualung-v1.mp3`.
- **Aprovada de primeira** (13/12): "o drop ficou pedrada demais, ficou zica". Até 1:36 ele achou "bem parecido" com o
  original e decidiu deixar assim: "a pessoa acha que já conhece a música" (o contraste faz o drop). Falta: arte, vídeo, commit.

## 13/12/2026 — Aqualung, versão CURTA toda eletrônica (`musicas/aqualung-curta/`), v1, aprovada
- Pedido: "não precisa da música inteira, uma inteira eletrônica, bem mais curta" + "deixa a voz um pouco só, os pedaços
  principais, repetir algumas palavras". 3:22, 135,9 bpm do começo ao fim. Usa os stems da longa (`../aqualung/dados`).
- Do original: as 6 notas do riff e pedaços da voz (park bench, sun streaking cold, old man, feeling alone, my friend, o
  grito), colados no tempo e repetidos com eco, nunca esticados ("alone" dura ~2 pulsos). Drops iguais aos da longa,
  mais "alone"/"park bench" em poucos pontos.
- Energia: intro −22,7 / groove −18,4 / respiro −18,7 / drop 1 −14,3 / respiro 2 −17,9 / drop 2 −13,4. −14 LUFS.
- `bash musicas/aqualung-curta/fazer.sh v1` → `saida/aqualung-curta-v1.mp3`.
- Decisão dele (13/12): "a gente vai só nessa curta". A longa fica guardada, sem vídeo.
- **Aprovada de primeira** (13/12): "ficou braba demais, curti, esse drop ficou foda". Vídeo: `bash musicas/aqualung-curta/fazer_video.sh v1`,
  arte dele (`~/Aqualung.png`, 5:4) inteira à direita, créditos na coluna da esquerda. Falta: commit.
