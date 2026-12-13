<div align="center">

# BEATNATOR

**Um estúdio para tocar, aprender e fazer música eletrônica, pela mão ou conversando com uma IA.**

Instrumentos de tela no navegador · um motor de síntese escrito do zero em Python · uma maga chamada Lied

![O Palco do Beatnator: The Entertainer em partitura, com as notas caindo sobre o piano](docs/palco.png)

</div>

## O que é

O Beatnator começou com uma pergunta: e se uma peça clássica fosse *repensada* como música de pista, em vez de ganhar
uma batida por baixo? Para responder, nasceu um motor de som em Python. Depois veio o app em volta dele.

São três partes:

| Parte | O que faz |
|---|---|
| **`app/`** | O estúdio: React + WebAudio, no navegador ou como app de desktop (Tauri) |
| **`motor/`** | O som: osciladores, bateria, efeitos, mixagem e master, só com NumPy e SciPy |
| **`musicas/`** | Os scripts das faixas: cada música é um programa que escreve o próprio áudio |

> [!NOTE]
> **Aqui não tem música, só software.** Nenhum áudio, vídeo, partitura ou dado extraído de gravação está no
> repositório. Os scripts de `musicas/` ficam como registro de como cada faixa foi construída.

## O app

- **Palco.** Abre um MIDI ou MusicXML e as notas saem da partitura e caem sobre o instrumento. Dá para ouvir, tocar
  junto ou tocar livre.
- **Aprender.** Lições curtas com a Lied, da primeira nota ao primeiro acorde.
- **Criar.** Escolhe um clima, desenha a melodia numa grade que só tem notas do tom, e já é música.
- **Estúdio.** As faixas renderizadas, versão por versão, com capítulos e a conversa com a IA ao lado.

São **16 instrumentos de tela** (teclado, órgão, pads, bateria, braço de violão, harpa, lâminas, kalimba, handpan,
sanfona, sopro, arco, voz, pad XY, grade de luzes e toca-discos) e **35 timbres**. Quase tudo é sintetizado na hora, e
dá para gravar um som no microfone e tocá-lo como instrumento.

| Aprender | Criar |
|---|---|
| ![Aprender: a Lied ensina as sete notas, com a próxima tecla acesa](docs/aprender.png) | ![Criar: acordes por clima e melodia em piano roll](docs/criar.png) |

### Rodar

Precisa de Node 22.18 ou mais novo, pnpm e do [Benjamim](https://github.com/Marcelao98/Benjamim), a ponte com a IA,
clonado **na pasta ao lado**:

```bash
git clone https://github.com/Marcelao98/Benjamim
git clone https://github.com/Marcelao98/Beatnator

cd Benjamim && pnpm install && pnpm pack:local     # gera os pacotes que o app usa
cd ../Beatnator/app && pnpm install

bash baixar-piano.sh     # amostras do piano (Salamander, CC BY 3.0)
pnpm estante             # monta a estante com peças de domínio público
pnpm dev                 # http://localhost:5180
```

Para ligar a conversa com a IA, use `bash rodar.sh` no lugar de `pnpm dev`. Ele precisa do Claude Code ou do Codex
instalado. Sem nenhum dos dois, o resto do app funciona normalmente.

## O motor

Tudo começa em uma onda dente de serra. Daí saem supersaw, baixo acid, coro com formantes, guitarra distorcida,
tímpano, bumbo e o resto.

```bash
pip install -r requirements.txt
python exemplos/primeira_batida.py batida.wav      # 8 compassos de trance
```

| Arquivo | O que tem |
|---|---|
| `sinte.py` | osciladores, instrumentos, bateria, filtros, sidechain, reverb, delay, master |
| `pista.py` | faz uma pista seguir uma gravação batida por batida, com 13 kits de gênero (house, psy, techno, dnb, trip-hop…) |
| `preparar_gravacao.py` | separa voz e instrumentos, acha as batidas e a harmonia |
| `voz.py`, `fala.py` | canto, fala, sussurro e robô (os modelos de voz são baixados à parte) |

### Ideias que guiam o som

- **Repensar, não decorar.** Os temas viram ganchos e a forma é a da pista: intro, respiro, subida, drop.
- **A voz gravada nunca é esticada.** Se alguém canta, é a pista que segue a pessoa.
- **O silêncio vem antes do drop.** Contraste bate mais forte que volume.
- **Medir tudo, mas quem aprova é o ouvido.** O programa confere volume, tom e tempo. Se ficou bom, só gente diz.

### Um truque para roubar: modulação métrica

Em uma das faixas, o solo anda a 181 bpm e o drop a 136. Parece uma freada, mas 136 é três quartos de 181. Basta o
bumbo contar 3 batidas a cada 4 nos últimos compassos do solo, e o drop só *continua*. O pé de quem escuta nem percebe
a troca.

## A Lied

A Lied (fala-se "lid", *canção* em alemão) é a maga que mora no app. Ela ensina, comenta e, pela IA, trabalha nas
faixas. Tem regras próprias: todo termo técnico vem traduzido na mesma frase, e ela nunca finge que ouviu o que não
pode ouvir. A personalidade completa está em [`app/Lied-Personalidade.md`](app/Lied-Personalidade.md).

## O processo

Este projeto é feito em dupla, por uma pessoa e uma IA, e o caminho inteiro está anotado.

- [`PROCESSO.md`](PROCESSO.md): o diário, com cada decisão, cada versão recusada e cada "ficou zica".
- [`docs/ROADMAP.md`](docs/ROADMAP.md): o que já existe e o que falta para virar um estúdio completo.
- [`AGENTS.md`](AGENTS.md): as instruções que a IA segue aqui dentro.

## Limites de hoje

- Os scripts de `musicas/` não rodam sozinhos: dependem de gravações e notas que ficaram de fora de propósito.
- O app e o motor ainda não dividem um formato de projeto. É o próximo grande passo do roadmap.
- O app foi testado só em Linux.

## Créditos

Piano: [Salamander Grand Piano](https://github.com/sfzinstruments/SalamanderGrandPiano), de Alexander Holm (CC BY 3.0),
na versão do Tone.js. Partituras da estante: [Mutopia Project](https://www.mutopiaproject.org/), domínio público.
