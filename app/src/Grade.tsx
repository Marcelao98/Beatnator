// A grade de luzes: um sequenciador de passos. Cada coluna é um instante do compasso (16 semicolcheias), cada linha
// é uma nota (ou uma peça, com o timbre Bateria). Casa acesa = a nota soa quando a luz que corre passa por ela, em loop.
// Clicar acende e apaga; arrastar pinta; com Shift, a casa fica acentuada (soa mais forte). A barra de espaço liga e desliga.
// Não é instrumento de tocar junto com as notas caindo: ela toca em loop, no andamento da música aberta.
import { useEffect, useRef, useState } from 'react';
import { useTeclas, type Frontend, type PropsDeTela } from './instrumento';
import { BATERIA, motor, type InstId } from './motor';
import { nome } from './teoria';

const PASSOS = 16;
const ESCALA = [74, 72, 69, 67, 64, 62, 60, 57];              // pentatônica menor de Lá, do agudo pro grave: qualquer combinação soa bem
const PECAS = [49, 46, 42, 39, 45, 37, 38, 36];
const vazia = () => ESCALA.map(() => new Array<number>(PASSOS).fill(0));
// o desenho da pessoa sobrevive a trocar de instrumento e voltar (um pra notas, outro pra bateria)
const GUARDADA: Record<'notas' | 'bateria', number[][]> = { notas: vazia(), bateria: vazia() };
for (const [linha, passos] of [[7, [0, 4, 8, 12]], [6, [4, 12]], [2, [2, 6, 10, 14]]] as [number, number[]][]) for (const p of passos) GUARDADA.bateria[linha][p] = 1;

export function Grade({ timbre, bpm: bpmDaMusica }: PropsDeTela) {
  const qual = timbre === 'bateria' ? 'bateria' : 'notas', linhas = qual === 'bateria' ? PECAS : ESCALA;
  const [casas, setCasas] = useState(GUARDADA[qual]);
  const [tocando, setTocando] = useState(false);
  const [bpmProprio, setBpm] = useState(120);
  const [balanco, setBalanco] = useState(0);
  const [pos, setPos] = useState(-1);
  const bpm = bpmDaMusica ?? bpmProprio;
  const e = useRef({ casas, timbre, linhas, bpm, balanco, pinta: -1 }); Object.assign(e.current, { casas, timbre, linhas, bpm, balanco });
  useEffect(() => { setCasas(GUARDADA[qual]); }, [qual]);
  useEffect(() => { GUARDADA[qual] = casas; }, [casas]);

  useEffect(() => {
    if (!tocando) { setPos(-1); return; }
    let passo = 0, proximo = motor.agora() + 0.06, quadro = 0; const fila: { p: number; t: number }[] = [];
    const tique = () => {
      const s = e.current, semi = 60 / s.bpm / 4, agora = motor.agora();
      while (proximo < agora + 0.12) {
        const t = proximo + (passo % 2 ? s.balanco * semi : 0);          // balanço (swing): os passos ímpares atrasam um pouco
        s.linhas.forEach((midi: number, l: number) => { const v = s.casas[l][passo]; if (v) motor.notaDe(s.timbre as InstId, midi, t, semi * 1.6, v === 2 ? 1 : 0.6); });
        fila.push({ p: passo, t }); proximo += semi; passo = (passo + 1) % PASSOS;
      }
    };
    const luz = () => { quadro = requestAnimationFrame(luz); const agora = motor.agora(); let p = -1; while (fila.length && fila[0].t <= agora) p = fila.shift()!.p; if (p >= 0) setPos(p); };
    tique(); const relogio = window.setInterval(tique, 25); quadro = requestAnimationFrame(luz);
    return () => { window.clearInterval(relogio); cancelAnimationFrame(quadro); };
  }, [tocando]);

  useTeclas((c) => { if (c !== 'Space') return false; motor.ligar(); setTocando((t) => !t); return true; }, () => {});

  const poe = (l: number, p: number, v: number) => setCasas((c) => (c[l][p] === v ? c : c.map((linha, i) => (i === l ? linha.map((x, k) => (k === p ? v : x)) : linha))));
  const aperta = (l: number, p: number, ev: React.PointerEvent) => {
    ev.preventDefault(); (ev.target as Element).releasePointerCapture?.(ev.pointerId);       // solta a captura do toque, pra arrastar por cima das outras casas
    const v = ev.shiftKey ? (casas[l][p] === 2 ? 0 : 2) : casas[l][p] ? 0 : 1; e.current.pinta = v; poe(l, p, v);
    if (v) motor.notaDe(timbre, linhas[l], motor.agora() + 0.01, 0.3, v === 2 ? 1 : 0.6);
  };

  return (
    <div className="luzeiro" onPointerUp={() => { e.current.pinta = -1; }} onPointerLeave={() => { e.current.pinta = -1; }}>
      <div className="comandos">
        <button className="tocar" onClick={() => { motor.ligar(); setTocando(!tocando); }}>{tocando ? '■ Parar' : '▶ Loop'}</button>
        <label>{Math.round(bpm)} bpm{bpmDaMusica ? <small>da música</small> : <input type="range" min={60} max={180} step={1} value={bpmProprio} onChange={(x) => setBpm(Number(x.target.value))} />}</label>
        <label title="Balanço (swing): atrasa os passos pares, o ritmo fica gingado">balanço<input type="range" min={0} max={0.5} step={0.02} value={balanco} onChange={(x) => setBalanco(Number(x.target.value))} /></label>
        <button onClick={() => setCasas(vazia())}>Limpar</button>
      </div>
      <div className="luzes">
        {linhas.map((midi, l) => (
          <div key={midi} className="fila-luz">
            <b>{qual === 'bateria' ? BATERIA.find((b) => b.midi === midi)?.nome : nome(midi)}</b>
            {casas[l].map((v, p) => <i key={p} className={`${v ? 'ligada' : ''} ${v === 2 ? 'forte' : ''} ${p === pos ? 'correndo' : ''} ${p % 4 === 0 ? 't4' : ''}`} onPointerDown={(ev) => aperta(l, p, ev)} onPointerEnter={() => { if (e.current.pinta >= 0) poe(l, p, e.current.pinta); }} />)}
          </div>
        ))}
      </div>
    </div>
  );
}

export const grade: Frontend = {
  id: 'grade', nome: 'Grade de luzes', sobre: 'acende as casas e o loop toca', Tela: Grade, padrao: 'sino',
  geometria: () => null,
  dica: 'Acende as casas e aperta Loop (ou a barra de espaço): a luz corre da esquerda pra direita e toca o que estiver aceso. Com Shift a casa fica mais forte. Troca o som pra Bateria e as linhas viram as peças.',
};
