// A bateria, vista de cima, como quem senta no banco: chimbal à esquerda, caixa, dois tons em cima do bumbo, surdo à
// direita e os pratos em volta. Bater no meio da peça sai mais forte. No chimbal, perto da borda ele soa aberto.
// Teclado do computador: espaço = bumbo; D = caixa; A = chimbal, S = chimbal aberto; E e U = tons; J = surdo; Q = prato; O = condução.
// Nas notas que caem, as raias seguem as peças da esquerda pra direita.
import { useState } from 'react';
import { rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { BATERIA, pecaDe } from './motor';

type Peca = { midi: number; tecla: string; x: number; y: number; d: number; tipo: 'prato' | 'tambor' | 'bumbo'; aberto?: number };
/** x e y: o centro, em % da largura e da altura; d: o diâmetro, em % da altura */
const KIT: Peca[] = [
  { midi: 49, tecla: 'KeyQ', x: 20, y: 27, d: 48, tipo: 'prato' },
  { midi: 51, tecla: 'KeyO', x: 82, y: 30, d: 54, tipo: 'prato' },
  { midi: 42, tecla: 'KeyA', x: 10, y: 68, d: 38, tipo: 'prato', aberto: 46 },
  { midi: 48, tecla: 'KeyE', x: 41, y: 25, d: 34, tipo: 'tambor' },
  { midi: 45, tecla: 'KeyU', x: 58, y: 25, d: 37, tipo: 'tambor' },
  { midi: 36, tecla: 'Space', x: 49.5, y: 73, d: 50, tipo: 'bumbo' },
  { midi: 38, tecla: 'KeyD', x: 31, y: 68, d: 40, tipo: 'tambor' },
  { midi: 41, tecla: 'KeyJ', x: 68, y: 68, d: 46, tipo: 'tambor' },
];
const RAIAS = [42, 46, 49, 38, 48, 36, 45, 41, 51];              // da esquerda pra direita, como as peças
const TROCA: Record<number, number> = { 39: 38, 37: 38, 44: 42, 54: 46, 56: 51, 35: 36, 63: 45 };       // o que o kit não tem cai na peça mais parecida
const TECLA_DE: Record<number, string> = { ...Object.fromEntries(KIT.map((p) => [p.midi, p.tecla])), 46: 'KeyS' };
const nomeDe = (midi: number) => BATERIA.find((b) => b.midi === midi)?.nome ?? '';

export function Bateria({ timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota });
  const [golpe, setGolpe] = useState<{ midi: number; n: number }>({ midi: 0, n: 0 });
  const bate = (midi: number, forca: number) => { toca.desliga(midi); toca.liga(midi, forca); setGolpe((g) => ({ midi, n: g.n + 1 })); window.setTimeout(() => toca.desliga(midi), 140); };
  useTeclas((c) => { const midi = Number(Object.entries(TECLA_DE).find(([, t]) => t === c)?.[0]); if (!midi) return false; bate(midi, 1); return true; }, () => {});
  return (
    <div className="bateria">
      {KIT.map((p) => {
        const acesa = acesas?.get(p.midi) ?? (p.aberto ? acesas?.get(p.aberto) : undefined), batendo = toca.apertadas.has(p.midi) || (!!p.aberto && toca.apertadas.has(p.aberto));
        return (
          <div key={p.midi} className={`peca ${p.tipo} ${batendo ? 'apertada' : ''} ${acesa ? 'acesa' : ''}`} style={{ left: `${p.x}%`, top: `${p.y}%`, height: `${p.d}%`, ...(acesa ? { '--cor': acesa } : {}) } as React.CSSProperties}
            onPointerDown={(ev) => {                         // no meio sai mais forte; no chimbal, a borda soa aberta
              ev.preventDefault(); const r = ev.currentTarget.getBoundingClientRect(), longe = Math.min(1, Math.hypot((ev.clientX - r.left) / r.width - 0.5, (ev.clientY - r.top) / r.height - 0.5) * 2);
              bate(p.aberto && longe > 0.6 ? p.aberto : p.midi, 1 - longe * 0.45);
            }}>
            <b>{nomeDe(p.midi)}</b><span className="letra">{rotuloDoCodigo(p.tecla)}{p.aberto ? ` · ${rotuloDoCodigo(TECLA_DE[p.aberto])} aberto` : ''}</span>
            {golpe.midi === p.midi || golpe.midi === p.aberto ? <u key={golpe.n} /> : null}
          </div>
        );
      })}
    </div>
  );
}

export const bateria: Frontend = {
  id: 'bateria', nome: 'Bateria', sobre: 'o kit visto do banco', Tela: Bateria, padrao: 'bateria', timbres: ['bateria'],
  geometria() {
    const l = 1 / RAIAS.length;
    return {
      notas: RAIAS, raia: (m) => { const i = RAIAS.indexOf(m); return i < 0 ? null : [i * l, (i + 1) * l]; },
      dobra: (m) => { const p = pecaDe(m); return RAIAS.includes(p) ? p : TROCA[p] ?? 38; },
      rotulo: (m) => (TECLA_DE[m] ? rotuloDoCodigo(TECLA_DE[m]) : null), escura: (m) => RAIAS.indexOf(m) % 2 === 1,
    };
  },
  dica: 'É a bateria vista do banco. Bate nas peças com o mouse ou o dedo: no meio sai mais forte, e na borda do chimbal ele soa aberto. No teclado: espaço é o bumbo, D a caixa, A e S o chimbal, E e U os tons, J o surdo, Q o prato e O a condução.',
};
