// Os pads: 16 pads de borracha numa grade 4×4, como numa bateria eletrônica de dedo (o pad 1 fica embaixo, à esquerda).
// Com o timbre Bateria, cada pad é uma peça; com qualquer outro timbre, os 16 pads são 16 notas seguidas a partir do Dó.
// O teclado do computador repete a grade: Z X C V é a fileira de baixo, depois A S D F, Q W E R e 1 2 3 4. Espaço = pad 1.
// Nas notas que caem, cada pad tem a sua raia (16 raias, na ordem dos pads), e o pad acende quando a nota chega.
import { useRef, useState } from 'react';
import { rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { BATERIA, INSTRUMENTOS, pecaDe, type InstId } from './motor';
import { nome } from './teoria';

const TECLAS = ['KeyZ', 'KeyX', 'KeyC', 'KeyV', 'KeyA', 'KeyS', 'KeyD', 'KeyF', 'KeyQ', 'KeyW', 'KeyE', 'KeyR', 'Digit1', 'Digit2', 'Digit3', 'Digit4'];
const BASE = 60;
const notasDe = (timbre: InstId) => (timbre === 'bateria' ? BATERIA.map((b) => b.midi) : TECLAS.map((_, i) => BASE + i));
const padDe = (codigo: string) => (codigo === 'Space' ? 0 : TECLAS.indexOf(codigo));

export function Pads({ timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota }), notas = notasDe(timbre);
  const [visor, setVisor] = useState<{ pad: number; forca: number } | null>(null);
  const n = useRef(notas); n.current = notas;
  const bate = (i: number, forca: number) => { toca.liga(n.current[i], forca); setVisor({ pad: i, forca }); };
  useTeclas((c) => { const i = padDe(c); if (i < 0) return false; bate(i, 1); return true; }, (c) => toca.desliga(n.current[padDe(c)]));
  const rotulo = (i: number) => (timbre === 'bateria' ? BATERIA[i].nome : `${nome(notas[i])}${Math.floor(notas[i] / 12) - 1}`);
  return (
    <div className="pads">
      <div className="visor">
        <small>PADS · 16</small>
        <strong>{visor ? rotulo(visor.pad) : INSTRUMENTOS.find((x) => x.id === timbre)?.nome}</strong>
        <span>{visor ? `pad ${visor.pad + 1}` : 'bate num pad'}</span>
        <div className="forca"><i style={{ width: `${(visor?.forca ?? 0) * 100}%` }} /></div>
      </div>
      <div className="bloco">
        {[3, 2, 1, 0].flatMap((fileira) => [0, 1, 2, 3].map((coluna) => {
          const i = fileira * 4 + coluna, m = notas[i];
          return (
            <div key={i} className={`pad f${fileira} ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`} style={acesas?.get(m) ? ({ '--cor': acesas.get(m) } as React.CSSProperties) : undefined}
              onPointerDown={(e) => {                        // mais perto do meio do pad = mais forte
                e.preventDefault(); const r = e.currentTarget.getBoundingClientRect(), dx = (e.clientX - r.left) / r.width - 0.5, dy = (e.clientY - r.top) / r.height - 0.5;
                bate(i, 1 - Math.min(0.5, Math.hypot(dx, dy)));
              }}
              onPointerUp={() => toca.desliga(m)} onPointerLeave={() => toca.desliga(m)} onPointerCancel={() => toca.desliga(m)}>
              <b>{rotulo(i)}</b>
              <span className="letra">{rotuloDoCodigo(TECLAS[i])}</span>
            </div>
          );
        }))}
      </div>
      <div className="visor dica"><small>TECLADO</small><span>1 2 3 4<br />Q W E R<br />A S D F<br />Z X C V</span><span>espaço = pad 1</span></div>
    </div>
  );
}

export const pads: Frontend = {
  id: 'pads', nome: 'Pads', sobre: 'bateria de dedo, 4×4', Tela: Pads, padrao: 'bateria',
  geometria(_ini, _fim, timbre) {
    const notas = notasDe(timbre), l = 1 / notas.length;
    return {
      notas, raia: (m) => { const i = notas.indexOf(m); return i < 0 ? null : [i * l, (i + 1) * l]; },
      dobra: (m) => (timbre === 'bateria' ? pecaDe(m) : BASE + (((m % 12) + 12) % 12)),
      rotulo: (m) => { const i = notas.indexOf(m); return i < 0 ? null : rotuloDoCodigo(TECLAS[i]); },
      escura: (m) => Math.floor(notas.indexOf(m) / 4) % 2 === 1, marca: (m) => notas.indexOf(m) % 4 === 0,
    };
  },
  dica: 'São 16 pads numa grade 4×4. Bate com o mouse ou o dedo (no meio do pad sai mais forte), ou no teclado: Z X C V é a fileira de baixo, depois A S D F, Q W E R e 1 2 3 4. Nas notas que caem, as raias seguem a ordem dos pads, de 4 em 4.',
};
