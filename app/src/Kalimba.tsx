// A kalimba: 17 lâminas de metal afinadas em Dó maior. A mais grave fica no meio e as notas sobem alternando os lados,
// então a melodia vai pulando de um polegar pro outro. As raias seguem a posição das lâminas (não a ordem das notas):
// é assim que se escreve tablatura de kalimba.
// Teclado do computador, da esquerda pra direita como as lâminas: Q A W S E D R F · G · H U J I K O L P.
import { useEffect, useRef } from 'react';
import { rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { nome } from './teoria';

const NOTAS = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84, 86, 88];      // Dó4 a Mi6
const MEIO = 8;
/** a posição (0 = esquerda, 16 = direita) da k-ésima nota: a mais grave no meio, depois esquerda, direita, esquerda… */
const posDe = (k: number) => (k === 0 ? MEIO : k % 2 ? MEIO - (k + 1) / 2 : MEIO + k / 2);
const POR_POS = NOTAS.map((_, p) => NOTAS[NOTAS.findIndex((__, k) => posDe(k) === p)]);
const TECLAS = ['KeyQ', 'KeyA', 'KeyW', 'KeyS', 'KeyE', 'KeyD', 'KeyR', 'KeyF', 'KeyG', 'KeyH', 'KeyU', 'KeyJ', 'KeyI', 'KeyK', 'KeyO', 'KeyL', 'KeyP'];
const dobra = (m: number) => { while (m < 60) m += 12; while (m > 88) m -= 12; return NOTAS.includes(m) ? m : m - 1; };

export function Kalimba({ timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota });
  const e = useRef({ soando: new Map<number, number>() });
  const belisca = (m: number, forca = 0.85) => {
    const s = e.current; window.clearTimeout(s.soando.get(m)); toca.desliga(m); toca.liga(m, forca);
    s.soando.set(m, window.setTimeout(() => { toca.desliga(m); s.soando.delete(m); }, 1600));
  };
  useEffect(() => () => { for (const t of e.current.soando.values()) window.clearTimeout(t); }, []);
  useTeclas((c) => { const p = TECLAS.indexOf(c); if (p < 0) return false; belisca(POR_POS[p]); return true; }, () => {});
  return (
    <div className="kalimba">
      <div className="ponte" />
      {POR_POS.map((m, p) => {
        const k = NOTAS.indexOf(m);
        return (
          <div key={m} className={`palheta ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`} style={{ '--comprimento': `${92 - k * 3.1}%`, ...(acesas?.get(m) ? { '--cor': acesas.get(m) } : {}) } as React.CSSProperties}
            onPointerDown={(ev) => { ev.preventDefault(); ev.currentTarget.releasePointerCapture?.(ev.pointerId); const r = ev.currentTarget.getBoundingClientRect(); belisca(m, 0.5 + 0.5 * Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height))); }}
            onPointerEnter={(ev) => { if (ev.buttons) belisca(m, 0.7); }}>
            <i><b>{nome(m)}{k >= 7 ? <sup>{k >= 14 ? '••' : '•'}</sup> : null}</b><span className="letra">{rotuloDoCodigo(TECLAS[p])}</span></i>
          </div>
        );
      })}
    </div>
  );
}

export const kalimba: Frontend = {
  id: 'kalimba', nome: 'Kalimba', sobre: 'lâminas de polegar, do meio pra fora', Tela: Kalimba, padrao: 'kalimba',
  timbres: ['kalimba', 'caixinha', 'sino', 'marimba', 'vibrafone', 'handpan', 'harpa', 'aco', 'rhodes', 'amostra'],
  geometria() {
    return { notas: POR_POS, raia: (m) => { const p = POR_POS.indexOf(m); return p < 0 ? null : [p / 17, (p + 1) / 17]; }, dobra, rotulo: (m) => { const p = POR_POS.indexOf(m); return p < 0 ? null : rotuloDoCodigo(TECLAS[p]); }, escura: (m) => POR_POS.indexOf(m) % 2 === 1, marca: (m) => POR_POS.indexOf(m) === MEIO };
  },
  dica: 'A lâmina do meio é a mais grave (tecla G) e as notas sobem alternando os lados: um polegar, depois o outro. Está afinada em Dó maior; nota com sustenido cai na lâmina vizinha. Na ponta da lâmina sai mais forte.',
};
