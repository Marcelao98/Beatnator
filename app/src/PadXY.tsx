// O pad XY, ou teremim: um plano onde o dedo anda. Pro lado muda a altura da nota (cada faixa vertical é uma nota, na
// mesma raia em que as notas do Palco caem); pra cima abre o filtro, pra baixo fecha. No modo livre a nota escorrega
// sem degrau, como num teremim; no modo "gruda nas notas" ela pula de nota em nota, afinada.
// No teclado do computador valem as mesmas teclas do piano (Z X C V… e Q W E R…).
import { useRef, useState } from 'react';
import { geometriaCromatica, guardado, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { SEMITOM } from './Teclado';
import { PRETA, nome } from './teoria';

type Deslize = 'livre' | 'notas';
const DESLIZE = guardado<Deslize>('beatnator-xy', 'livre', ['livre', 'notas']);

export function PadXY({ ini, fim, timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota }), deslize = DESLIZE.usar(), N = fim - ini + 1;
  const [ponto, setPonto] = useState<{ x: number; y: number } | null>(null);
  const e = useRef({ dedo: -1, raiz: 0, atual: 0, deslize, teclas: new Map<string, number>() }); e.current.deslize = deslize;
  const base = Math.ceil(ini / 12) * 12;

  const le = (ev: React.PointerEvent<HTMLDivElement>) => {
    const r = ev.currentTarget.getBoundingClientRect(), fx = Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width)), fy = Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height));
    const exata = Math.min(fim, Math.max(ini, ini - 0.5 + fx * N));      // a altura sem arredondar: o meio de cada raia é a nota afinada
    return { fx, fy, exata, nota: Math.round(exata) };
  };
  const move = (ev: React.PointerEvent<HTMLDivElement>) => {
    const s = e.current; if (ev.pointerId !== s.dedo) return;
    const p = le(ev); setPonto({ x: p.fx, y: p.fy });
    toca.continuo('bend', (s.deslize === 'livre' ? p.exata : p.nota) - s.raiz); toca.continuo('filtro', 1 - p.fy * 0.8);
    if (p.nota !== s.atual) { toca.desliza(s.atual, p.nota); s.atual = p.nota; }
  };
  const solta = (ev: React.PointerEvent<HTMLDivElement>) => { const s = e.current; if (ev.pointerId !== s.dedo) return; s.dedo = -1; toca.desliga(s.atual); toca.continuo('bend', 0); setPonto(null); };

  useTeclas((c) => {
    const st = SEMITOM.get(c); if (st === undefined || base + st > fim) return false;
    toca.continuo('filtro', 1); e.current.teclas.set(c, base + st); toca.liga(base + st, 0.85); return true;
  }, (c) => { const m = e.current.teclas.get(c); if (m !== undefined) { e.current.teclas.delete(c); toca.desliga(m); } });

  const notas: number[] = []; for (let m = ini; m <= fim; m++) notas.push(m);
  return (
    <div className={`xy ${ponto ? 'tocando' : ''}`}
      onPointerDown={(ev) => {
        const s = e.current; if (s.dedo >= 0) return; ev.preventDefault(); ev.currentTarget.setPointerCapture(ev.pointerId);
        const p = le(ev); s.dedo = ev.pointerId; s.raiz = s.atual = p.nota; setPonto({ x: p.fx, y: p.fy });
        toca.continuo('bend', s.deslize === 'livre' ? p.exata - p.nota : 0); toca.continuo('filtro', 1 - p.fy * 0.8); toca.liga(p.nota, 0.85);
      }}
      onPointerMove={move} onPointerUp={solta} onPointerCancel={solta}>
      {notas.map((m) => (
        <div key={m} className={`faixa ${PRETA[((m % 12) + 12) % 12] ? 'escura' : ''} ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`} style={acesas?.get(m) ? ({ '--cor': acesas.get(m) } as React.CSSProperties) : undefined}>
          {!PRETA[((m % 12) + 12) % 12] && N <= 40 ? <span>{nome(m)}{m % 12 === 0 ? <sub>{Math.floor(m / 12) - 1}</sub> : null}</span> : null}
        </div>
      ))}
      <em className="eixo-y">↑ aberto · fechado ↓</em>
      {ponto && <i className="ponto" style={{ left: `${ponto.x * 100}%`, top: `${ponto.y * 100}%` }} />}
    </div>
  );
}

function BarraDoXY() {
  const d = DESLIZE.usar();
  return <label title="Livre: a nota escorrega sem degrau, como num teremim. Gruda: pula de nota em nota, sempre afinada.">Deslize<select value={d} onChange={(x) => { DESLIZE.por(x.target.value as Deslize); x.target.blur(); }}><option value="livre">livre (teremim)</option><option value="notas">gruda nas notas</option></select></label>;
}

export const padXY: Frontend = {
  id: 'xy', nome: 'Pad XY', sobre: 'teremim: a nota escorrega', Tela: PadXY, Barra: BarraDoXY, padrao: 'teremim',
  timbres: ['teremim', 'solo', 'arco', 'coro', 'supersaw', 'pad', 'acid', 'chip', 'orgao', 'metais', 'reese', 'sub', 'baixo', 'guitarra', 'sino', 'rhodes', 'pluck', 'violino', 'flauta', 'amostra'],
  faixa: (lo, hi) => (hi - lo > 36 ? [48, 84] : [lo, hi]),
  geometria: geometriaCromatica,
  dica: 'Encosta e arrasta: pro lado a nota sobe e desce, pra cima o som abre e pra baixo ele fecha. Cada faixa é uma nota; no deslize livre ela escorrega sem degrau.',
};
