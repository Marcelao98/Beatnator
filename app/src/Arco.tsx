// O arco: violino, violoncelo, cordas. A nota só soa enquanto você ESFREGA: encosta na nota (pro lado escolhe a altura,
// como no pad XY) e balança o ponteiro pra cima e pra baixo, como um arco indo e voltando. Mais rápido = mais forte;
// parou, o som morre. Um balanço pequeno pro lado faz a nota tremer (vibrato).
// No teclado do computador valem as teclas do piano, com o som cheio.
import { useEffect, useRef, useState } from 'react';
import { geometriaCromatica, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { SEMITOM } from './Teclado';
import { PRETA, nome } from './teoria';

export function Arco({ ini, fim, timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota }), N = fim - ini + 1, base = Math.ceil(ini / 12) * 12;
  const [ponto, setPonto] = useState<{ x: number; y: number; v: number } | null>(null);
  const e = useRef({ dedo: -1, raiz: 0, atual: 0, y: 0, t: 0, vol: 0, quadro: 0, teclas: new Map<string, number>() });
  useEffect(() => () => cancelAnimationFrame(e.current.quadro), []);

  const le = (ev: React.PointerEvent<HTMLDivElement>) => {
    const r = ev.currentTarget.getBoundingClientRect(), fx = Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width)), exata = Math.min(fim, Math.max(ini, ini - 0.5 + fx * N));
    return { fx, fy: Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height)), exata, nota: Math.round(exata) };
  };
  const solta = (ev: React.PointerEvent<HTMLDivElement>) => {
    const s = e.current; if (ev.pointerId !== s.dedo) return;
    s.dedo = -1; cancelAnimationFrame(s.quadro); toca.desliga(s.atual); toca.continuo('bend', 0); setPonto(null);
    window.setTimeout(() => { if (e.current.dedo < 0) toca.continuo('volume', 1); }, 300);       // devolve o volume só depois que a nota morreu
  };
  useTeclas((c) => {
    const st = SEMITOM.get(c); if (st === undefined || base + st > fim) return false;
    toca.continuo('volume', 1); e.current.teclas.set(c, base + st); toca.liga(base + st, 0.85); return true;
  }, (c) => { const m = e.current.teclas.get(c); if (m !== undefined) { e.current.teclas.delete(c); toca.desliga(m); } });

  const notas: number[] = []; for (let m = ini; m <= fim; m++) notas.push(m);
  return (
    <div className="arco"
      onPointerDown={(ev) => {
        const s = e.current; if (s.dedo >= 0) return; ev.preventDefault(); ev.currentTarget.setPointerCapture(ev.pointerId);
        const p = le(ev); Object.assign(s, { dedo: ev.pointerId, raiz: p.nota, atual: p.nota, y: ev.clientY, t: performance.now(), vol: 0.25 });
        toca.continuo('volume', s.vol); toca.continuo('bend', 0); toca.liga(p.nota, 0.9); setPonto({ x: p.fx, y: p.fy, v: s.vol });
        const some = () => { s.quadro = requestAnimationFrame(some); s.vol *= 0.9; toca.continuo('volume', s.vol); };      // sem esfregar, o som vai embora
        s.quadro = requestAnimationFrame(some);
      }}
      onPointerMove={(ev) => {
        const s = e.current; if (ev.pointerId !== s.dedo) return;
        const p = le(ev), agora = performance.now(), dt = Math.max(1, agora - s.t), rapidez = Math.abs(ev.clientY - s.y) / dt;      // pixels por milissegundo
        s.y = ev.clientY; s.t = agora; s.vol = Math.min(1, Math.max(s.vol, rapidez * 0.9)); toca.continuo('volume', s.vol);
        toca.continuo('bend', p.nota - s.raiz + (p.exata - p.nota) * 0.5);
        if (p.nota !== s.atual) { toca.desliza(s.atual, p.nota); s.atual = p.nota; }
        setPonto({ x: p.fx, y: p.fy, v: s.vol });
      }}
      onPointerUp={solta} onPointerCancel={solta}>
      {notas.map((m) => (
        <div key={m} className={`faixa ${PRETA[((m % 12) + 12) % 12] ? 'escura' : ''} ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`} style={acesas?.get(m) ? ({ '--cor': acesas.get(m) } as React.CSSProperties) : undefined}>
          {!PRETA[((m % 12) + 12) % 12] && N <= 40 ? <span>{nome(m)}{m % 12 === 0 ? <sub>{Math.floor(m / 12) - 1}</sub> : null}</span> : null}
        </div>
      ))}
      <em className="eixo-y">esfrega ↕ pra soar · mais rápido = mais forte</em>
      {ponto && <i className="vara" style={{ left: `${ponto.x * 100}%`, top: `${ponto.y * 100}%`, opacity: 0.45 + 0.55 * ponto.v }} />}
    </div>
  );
}

export const arco: Frontend = {
  id: 'arco', nome: 'Arco', sobre: 'violino e cordas: esfregar pra soar', Tela: Arco, padrao: 'violino',
  timbres: ['violino', 'arco', 'coro', 'flauta', 'teremim', 'metais', 'orgao', 'pad', 'supersaw', 'solo'],
  faixa: (lo, hi) => (hi - lo > 36 ? [55, 88] : [lo, hi]),
  geometria: geometriaCromatica,
  dica: 'Aqui a nota só soa enquanto você esfrega: encosta na nota e balança o ponteiro pra cima e pra baixo, como um arco. Mais rápido sai mais forte; parou, o som morre. Pro lado muda a nota.',
};
