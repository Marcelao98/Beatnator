# Roadmap do Beatnator

Objetivo: um software completo para fazer e tocar música, tanto pela IA quanto pela mão, em que os dois caminhos
editam o mesmo projeto.

**Regra de commit:** cada etapa entregue é um commit próprio na `main` (1.1, 1.2, … 2.1, … E1, …; em M4 a M7, cada
item da lista), com a mensagem começando pelo código da etapa, ex.: `M1.1: contrato de instrumento`. Ao fechar uma
etapa, marcar aqui com ✅ e a data.

### Ponto de partida (08/12/2026)

| Parte | O que existe | Limite |
|---|---|---|
| `motor/` (Python) | ~30 instrumentos, 13 kits de gênero, canto, fala, pista que segue gravação, master | cada faixa é um script (`arranjo.py`); só edita quem programa; render offline |
| `app/` Palco, Aprender | notas caindo, MIDI/MusicXML, lições | amarrados ao `Teclado.tsx` (`geometria`, `teclaDe`) |
| `app/` Criar | grade de colcheias por grau da escala, 3 camadas + bateria, salvo no `localStorage` | não chega ao motor Python; sem arquivo de projeto |
| `app/` Estúdio | faixas, versões, capítulos, conversa com a IA (Benjamim) | a IA só cria/reescreve scripts; não edita um trecho de um projeto |
| `motor.ts` (WebAudio) | 5 instrumentos em tempo real | timbres não batem com o render final |

Os dois problemas de arquitetura: (1) entrada de notas acoplada ao teclado; (2) não há um formato de projeto em
dados, então app, motor e IA não compartilham nada editável.

### Ordem e dependências

```
M1 instrumentos de tela ──────────────┐
M2 formato de projeto + render ──┬── M3 edição pela IA ──┐
                                 └── M4 editor manual ───┼── M5 mesa e entrada ── M6 medidas e saída ── M7 distribuição
```

M1 não depende de M2 e vem primeiro porque é o que mais diverte. M3 vem antes de M4 porque a IA edita o arquivo
direto: precisa só de visualização e seleção, não do editor inteiro.

### M1 — Instrumentos de tela ✅ 08/12/2026

Tocar com outras interfaces além do teclado.

- ✅ **1.1 Contrato de instrumento** (`app/src/instrumento.ts`). Interface única: `notaLiga(midi, força)`, `notaDesliga(midi)`,
  `contínuo(parâmetro, valor)` (bend, filtro, volume). Cada frontend declara sua geometria (onde cada nota fica na
  tela) para o Palco desenhar as notas caindo sobre ele. `Teclado.tsx` vira a primeira implementação.
- ✅ **1.2 Palco e Aprender sobre o contrato**, sem importar `Teclado` direto.
- ✅ **1.3 Quatro frontends** (`Pads.tsx`, `Braco.tsx`, `PadXY.tsx`, `Grade.tsx`; registro em `frontends.ts`): bateria de pads; braço de violão/guitarra/baixo (acorde + rasgueado, bend); pad XY /
  teremim; grade de luzes (notas e loops).
- ✅ **1.4 Timbres no tempo real** portados de `sinte.py`/`pista.py` para `motor.ts`: rhodes, acid, pluck, arco, metais,
  guitarra + solo, coro, reese, sub, tímpano, kits de bateria. Mais órgão, sino FM e 808.
- ✅ **1.5 Seletor** de frontend × timbre (qualquer timbre em qualquer frontend que faça sentido).

Como ficou: os pads são 12 numa fileira (cada pad é uma raia); o braço fica de pé, com as cordas como raias e as
casas 0 a 4; a grade de luzes é um sequenciador de 16 passos e não entra no "tocar junto". Conferido por teste
automático no navegador (os 21 timbres montam, os 4 frontends tocam por mouse e teclado, o "tocar junto" conta a
nota em pads, braço e pad XY). **Não conferido: como soa** — os timbres novos precisam do ouvido dele — e o toque
em tela de celular/tablet.

Pronto quando: uma partitura da estante toca no Palco em modo "tocar" com pads e com o braço; os 4 frontends
funcionam com mouse, toque e teclado do computador; latência percebida igual à do piano atual.

### M1b — Segunda leva de instrumentos ✅ 08/12/2026 (parcial)

- ✅ **1b.1 Pads 4×4 e bateria refeita.** Os pads viraram um controlador de 16 pads (grade 4×4, visor, teclado em
  grade `1234/QWER/ASDF/ZXCV`); a bateria tem 16 peças com receitas de bateria eletrônica e ganho alto com limitador.
  Medido no navegador: pico em −2,9 dB (não estoura) e RMS de 4 a 15 dB acima da versão anterior.
- ✅ **1b.2 Timbres:** cravo, marimba, xilofone, vibrafone, kalimba, harpa, caixinha de música, handpan, tambor de
  aço, violino, flauta. Total no tempo real: 33.
- ✅ **1b.3 Frontends:** lâminas (`Laminas.tsx`), handpan (`Handpan.tsx`), arco (`Arco.tsx`).
- ✅ **1b.4 Sampler de microfone:** timbre "Gravado por você" (`Gravador.tsx`, `motor.gravar`). Testado só com o
  microfone falso do Chrome; falta testar com microfone de verdade.
- **Falta:** sanfona, sopro (furos + soprar no microfone), toca-discos, voz → nota, instrumentos gravados nota por
  nota (dependem de achar amostras CC0). Nenhum timbre novo foi ouvido por ele ainda.

### M1c — Menu de instrumentos e terceira leva ✅ 08/12/2026

- ✅ **1c.1 Menu de instrumentos** (`MenuDeInstrumentos.tsx`): trilho de ícones ao lado do palco, que abre com os
  nomes ao passar o mouse (no desenho do menu lateral do KOFstation), e menu rápido no botão direito com os
  instrumentos e os sons por família.
- ✅ **1c.2 Timbres:** órgão com 9 puxadores (registros) ajustáveis, órgão de tubos, sanfona. Total: 35.
- ✅ **1c.3 Frontends:** harpa (`Harpa.tsx`: cordas do tom escolhido, glissando), órgão (`Orgao.tsx`: dois teclados
  e puxadores), kalimba (`Kalimba.tsx`: 17 lâminas do meio pra fora) e bateria (`Bateria.tsx`: o kit visto do
  banco). São 12 instrumentos de tela.

### M1d — Quarta leva e menu geral ✅ 08/12/2026

- ✅ **1d.1 Base:** o motor ouve o microfone (volume e altura cantada, por autocorrelação, sem gravar nada) e aceita som
  de fora (os toca-discos); o teclado simples (`Manual`) passou a ser compartilhado entre órgão e sanfona.
- ✅ **1d.2 Frontends:** sanfona (`Sanfona.tsx`: teclado + 24 botões de baixo, acorde maior e menor, em quintas), sopro
  (`Sopro.tsx`: flauta de 7 furos, sopro forte sobe a oitava, dá pra soprar no microfone), voz → nota (`Voz.tsx`: canta
  e a nota vira o instrumento; modos afinado e livre) e toca-discos (`Decks.tsx`: dois pratos com as faixas do Estúdio,
  crossfader, andamento de vinil, filtro, cue, arrastar o disco). São 16 instrumentos de tela.
- ✅ **1d.3 Menu geral no botão direito:** no Palco, um menu só com tocar/pausar, do começo, ouvir/tocar junto,
  andamento, abrir arquivo, as partituras da estante, os instrumentos e os sons, e as abas do programa. Nas outras
  abas, o botão direito leva de uma aba pra outra.
- **Conferido só por teste automático** (com microfone falso do navegador). Falta o ouvido e o microfone de verdade:
  a afinação da voz, o limiar do sopro e o som da sanfona.
- **Do toca-discos ficou pra E11:** sincronia de batida, scratch com som e EQ de três bandas.
- **Deixado pra depois:** instrumentos gravados nota por nota (violão, sax, cavaquinho, pandeiro). Dependem de achar
  amostras de licença livre (CC0); enquanto isso o gravador do som "Seu" cobre o caso de uma nota só.

### M2 — Formato de projeto e render

Um arquivo que app, motor e IA leem e escrevem.

- **2.1 Esquema** `musicas/<id>/projeto.json`, versionado: andamento e mapa de tempo (inclui batidas de uma
  gravação), compasso, tom, seções, trilhas (instrumento, parâmetros, notas `{t, d, midi, vel}`), bateria por
  padrão, automações, mixagem (volume, pan, envios), referências a áudio gravado. Partir do `Musica` de `musica.ts`
  e da tabela `partituras`, que já são quase isso.
- **2.2 Renderizador** `motor/render.py projeto.json → saida/<prefixo>-vN.{wav,mp3}` usando `sinte.py` e os kits de
  `pista.py`. Render por trilha com cache em disco (limite de 7 GB de RAM).
- **2.3 Ponte de script.** `arranjo.py` continua valendo; um projeto pode ter uma trilha "script" para o que o
  formato ainda não expressa. As faixas antigas não são migradas.
- **2.4 Criar grava projeto** em arquivo (não só `localStorage`) e pede render pela API (`POST /api/render`, fila
  com progresso).
- **2.5 Prova:** converter uma faixa simples do disco (ex.: Trem Azul) e comparar com o render do script.

Pronto quando: um projeto feito no Criar renderiza pelo motor Python e aparece na prateleira do Estúdio; a faixa
convertida fica dentro de ±1 dB por seção em relação ao original.

Risco: o formato ficar pobre demais para os arranjos atuais. Mitigação: 2.3, e crescer o esquema guiado por faixa
real, não por especulação.

### M3 — Edição pela IA

A IA altera um trecho de um projeto existente, em vez de só gerar do zero.

- **3.1 Linha do tempo de leitura** no Estúdio: seções e trilhas do `projeto.json`, com seleção de seção, trilha ou
  intervalo de compassos.
- **3.2 Pedido com contexto:** a seleção vai junto na mensagem (`projeto`, `trilhas`, `compassos a–b`), estendendo o
  formato de comentário que já existe.
- **3.3 Edição como patch:** a IA altera o JSON; o app mostra o diff em termos musicais (notas
  adicionadas/removidas, parâmetros alterados) e oferece aceitar, recusar ou ouvir antes/depois do trecho.
- **3.4 Render parcial** só do trecho e das trilhas afetadas, para o ciclo pedir → ouvir ficar em segundos.
- **3.5 Histórico:** cada edição aceita é uma versão; desfazer volta ao JSON anterior.
- **3.6 Ferramentas para a IA** (CLI em `motor/`): validar projeto, medir trecho (volume, tom, energia), transpor,
  quantizar, listar notas de um intervalo.

Pronto quando: selecionar um refrão, pedir "mais pesado", ouvir antes/depois e aceitar ou recusar, sem tocar no
resto da faixa e sem sair do app.

### M4 — Editor manual

- Piano roll cromático com subdivisão livre, velocidade por nota, copiar/colar, quantizar.
- Arranjo: mover, duplicar e repetir seções; mudo/solo por trilha.
- Curvas de automação.
- Desfazer/refazer sobre o mesmo histórico de M3.
- Abrir/salvar projeto; importar MIDI e MusicXML para dentro de um projeto.

Pronto quando: dá para fazer uma faixa de 2 minutos inteira sem IA e sem editar arquivo à mão.

### M5 — Mesa e entrada

- Mixer: volume, pan, envios de reverb/delay, sidechain, medidores.
- Gravar o que se toca (qualquer frontend de M1) numa trilha, com metrônomo, contagem e quantização.
- Web MIDI (teclado e pads físicos).
- Trilhas de áudio: importar arquivo, gravar microfone, separar voz pelo app (`preparar_gravacao.py`), detectar
  batidas (`pista.py`).
- Sampler: áudio → instrumento tocável.

### M6 — Medidas e saída

- Painel por versão: LUFS, pico, espectro, curva de energia por seção, comparação entre versões. É também o que a
  IA lê, já que ela não ouve.
- Exportar WAV, MP3, MIDI, stems.
- Vídeo, descrição e créditos gerados pelo app (hoje `fazer_video.sh` e `descricao-youtube.txt` à mão).

### M7 — Distribuição

- Ambiente Python próprio (hoje depende do venv do Retronator) e `@benjamim/*` por versão publicada, não por `.tgz`
  local.
- Testes: esquema do projeto, render determinístico de um projeto de referência, contrato de instrumento.
- Instalador Tauri para Linux/Windows/macOS com o motor embutido.
- Mais lições no Aprender, usando os frontends de M1; partitura no Palco (`opensheetmusicdisplay` já está nas
  dependências).

### Trilha de música eletrônica (atravessa os marcos)

O motor Python já tem boa parte disso (kits por gênero, sidechain, acid, supersaw, subida, impacto, fita parando,
vocoder); o trabalho é expor no formato de projeto, no tempo real e na interface.

| Item | O quê | Marco |
|---|---|---|
| **E1 Sequenciador de passos** (parcial: a grade de M1.3 tem 16 passos, acento e balanço; faltam 32 passos, probabilidade, repetição e padrões A/B) | bateria em grade de 16/32 passos por peça, com swing, acento, probabilidade e repetição (ratchet) por passo; padrões A/B e viradas | M1 (frontend) + M2 (bateria por padrão no formato) |
| **E2 Sintetizador com botões** | osciladores (serra, quadrada, supersaw, FM), filtro com envelope, LFO sincronizado ao andamento, unison/detune, glide; presets salvos no projeto; mesmo preset soa igual em `motor.ts` e `sinte.py` | M1.4 + M2 |
| **E3 Arpejador e acordes** | arpejador (direção, oitavas, divisão, gate), acorde em uma tecla, trava de escala | M1 |
| **E4 Efeitos de pista** | delay sincronizado, reverb, distorção, bitcrusher, chorus/phaser/flanger, trance gate, stutter, fita parando, filtro de varredura; por trilha e no master | M5 (mixer) |
| **E5 Sidechain de primeira classe** | qualquer trilha "bombeia" com o bumbo (profundidade, soltura), visível no mixer | M2 (formato) + M5 |
| **E6 Forma de pista** | modelos de seção por gênero (intro → groove → breakdown → build → drop → respiro → drop 2 → outro), frases de 8/16 compassos; geradores de build (rolo de caixa, subida, corte de grave, 1 tempo de silêncio) e de impacto | M2 (seções) + M4 (arranjo) |
| **E7 Macros e automação ao vivo** | botões macro (um botão move vários parâmetros), gravar o movimento do pad XY como automação | M4 + M5 |
| **E8 Kits de gênero no app** | os 13 kits de `pista.py` (house, trance, psy, acid, techno, trip-hop, dnb, synthwave…) como ponto de partida escolhível: andamento, bateria, baixo e timbres | M2 |
| **E9 Fatiador e vocal chop** | cortar um áudio em fatias por batida ou transiente e tocar as fatias nos pads; loop com início/fim | M5 (sampler) |
| **E10 Modo ao vivo** | grade de clipes (cenas por seção, disparo quantizado ao compasso), mapeamento de controlador MIDI | M5 |
| **E11 Mesa de DJ** | dois decks com as faixas do Estúdio, detecção de BPM e tom, sincronia, crossfader, filtro, loop e cue; gravar o set | M6 |
| **E12 Checagens de pista** | grave em mono abaixo de ~120 Hz, energia por seção (drop > build, silêncio < −30 dB), LUFS alvo, colisão bumbo × baixo | M6 |

Restrições que valem aqui: voz gravada nunca é esticada (a sincronia do deck e do fatiador muda o andamento da
pista ou o ponto de corte, não a duração da voz); mudança de andamento dentro da faixa é dado do projeto (mapa de
tempo de M2.1), não exceção.

Menor conjunto que já dá um "fazedor de música eletrônica" utilizável: E1 + E2 + E3 + E5 + E6 + E8.

### Futuro — Geração de voz (depois de M7, sem etapas definidas ainda)

Já existe no motor, só por script: canto (`voz.py`, bancos DiffSinger em `vozes/`) e fala/sussurro/robô (`fala.py`).
Fica para uma parte própria: trilha de voz no formato de projeto (letra + notas), editor de letra alinhada à
melodia, escolha de cantor, voz como instrumento de tela e edição da voz pela IA. Os bancos de voz não são
redistribuíveis, o que precisa ser resolvido antes de entrar no instalador.

### Fora do escopo por enquanto

Plugins VST, colaboração em tempo real, celular, geração de áudio por modelo (a IA aqui escreve notas e parâmetros,
não onda).
