// O handpan: um disco de aço com uma nota grave no meio (o ding) e oito notas em volta, todas da mesma escala. Não
// existe nota errada: qualquer combinação soa bem. As notas sobem alternando os lados, como no instrumento de verdade.
// Teclado do computador: espaço é o ding; F J D K S L A ; sobem a escala alternando as mãos.
// Uma partitura qualquer é "dobrada" pra escala: cada nota vai pra nota do disco mais parecida.
import { useEffect, useRef } from 'react';
import { guardado, rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { nome } from './teoria';

type Escala = 'kurd' | 'penta' | 'hijaz';
const ESCALAS: Record<Escala, { nome: string; notas: number[] }> = {
  kurd: { nome: 'Ré menor (Kurd)', notas: [50, 57, 58, 60, 62, 64, 65, 67, 69] },
  penta: { nome: 'Dó maior pentatônica', notas: [48, 55, 57, 60, 62, 64, 67, 69, 72] },
  hijaz: { nome: 'Ré Hijaz (oriental)', notas: [50, 57, 58, 61, 62, 64, 65, 67, 69] },
};
const ESCALA = guardado<Escala>('beatnator-handpan', 'kurd', ['kurd', 'penta', 'hijaz']);
const TECLAS = ['Space', 'KeyF', 'KeyJ', 'KeyD', 'KeyK', 'KeyS', 'KeyL', 'KeyA', 'Semicolon'];
const agora = () => ESCALAS[ESCALA.ler()].notas;
/** a nota do disco mais parecida com esta: primeiro pela nota em si (qualquer oitava), depois pela distância */
const dobra = (m: number) => {
  let melhor = agora()[0], custo = Infinity;
  for (const n of agora()) { const d = (((m - n) % 12) + 12) % 12, c = Math.min(d, 12 - d) * 100 + Math.abs(m - n); if (c < custo) { custo = c; melhor = n; } }
  return melhor;
};

export function Handpan({ timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota }), notas = ESCALAS[ESCALA.usar()].notas;
  const e = useRef({ soando: new Map<number, number>(), notas }); e.current.notas = notas;
  const bate = (i: number, forca = 0.85) => {
    const s = e.current, m = s.notas[i]; window.clearTimeout(s.soando.get(m)); toca.desliga(m); toca.liga(m, forca);
    s.soando.set(m, window.setTimeout(() => { toca.desliga(m); s.soando.delete(m); }, 2200));
  };
  useEffect(() => () => { for (const t of e.current.soando.values()) window.clearTimeout(t); }, []);
  useTeclas((c) => { const i = TECLAS.indexOf(c); if (i < 0) return false; bate(i); return true; }, () => {});
  return (
    <div className="handpan">
      <div className="disco">
        {notas.map((m, i) => {
          const k = i - 1, lado = k % 2 === 0 ? -1 : 1, ang = ((22.5 + 45 * Math.floor(k / 2)) * Math.PI) / 180;      // sobe alternando esquerda e direita, a partir de baixo
          const pos = i === 0 ? { left: '50%', top: '50%' } : { left: `${50 + lado * Math.sin(ang) * 35}%`, top: `${50 + Math.cos(ang) * 35}%` };
          return (
            <div key={i} className={`campo ${i === 0 ? 'ding' : ''} ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`} style={{ ...pos, ...(acesas?.get(m) ? { '--cor': acesas.get(m) } : {}) } as React.CSSProperties}
              onPointerDown={(ev) => { ev.preventDefault(); const r = ev.currentTarget.getBoundingClientRect(); bate(i, 1 - Math.min(0.5, Math.hypot((ev.clientX - r.left) / r.width - 0.5, (ev.clientY - r.top) / r.height - 0.5))); }}>
              <b>{nome(m)}<sub>{Math.floor(m / 12) - 1}</sub></b><span className="letra">{rotuloDoCodigo(TECLAS[i])}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function BarraDoHandpan() {
  const v = ESCALA.usar();
  return <label title="A escala em que o disco está afinado. Todas as notas combinam entre si.">Afinação<select value={v} onChange={(x) => { ESCALA.por(x.target.value as Escala); x.target.blur(); }}>{(Object.keys(ESCALAS) as Escala[]).map((k) => <option key={k} value={k}>{ESCALAS[k].nome}</option>)}</select></label>;
}

export const handpan: Frontend = {
  id: 'handpan', nome: 'Handpan', sobre: 'disco de aço: não existe nota errada', Tela: Handpan, Barra: BarraDoHandpan, padrao: 'handpan',
  timbres: ['handpan', 'aco', 'kalimba', 'marimba', 'vibrafone', 'sino', 'harpa', 'caixinha', 'rhodes', 'piano', 'pluck', 'amostra'],
  geometria() {
    // lê a afinação na hora de usar: trocar de escala muda as raias sem precisar redesenhar o Palco
    const i = (m: number) => agora().indexOf(m);
    return { get notas() { return agora(); }, raia: (m) => (i(m) < 0 ? null : [i(m) / 9, (i(m) + 1) / 9]), dobra, rotulo: (m) => (i(m) < 0 ? null : rotuloDoCodigo(TECLAS[i(m)])), escura: (m) => i(m) % 2 === 1 };
  },
  dica: 'O círculo do meio é a nota grave (espaço); as outras sobem alternando os lados: F J D K S L A ;. Todas são da mesma escala, então qualquer coisa que você bater combina. Dá pra trocar a afinação na barra.',
};
