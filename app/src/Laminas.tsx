// As lâminas: marimba, xilofone, vibrafone, kalimba, harpa. Duas fileiras como no instrumento de verdade: as notas
// naturais embaixo, os sustenidos em cima, e as lâminas vão encurtando conforme a nota sobe. Cada lâmina fica na mesma
// raia de uma tecla de piano. Bater é clicar; arrastar por cima das lâminas com o botão apertado é o glissando (a varrida).
// No teclado do computador valem as teclas do piano (Z X C V… e Q W E R…), e as setas ← → mudam a oitava.
import { useEffect, useRef, useState } from 'react';
import { dobraNaFaixa, rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { SEMITOM, geometria } from './Teclado';
import { PRETA, nome } from './teoria';

let BASE = 60;      // o Dó em que começa a fileira Z X C V agora (o desenho das notas caindo lê daqui)
const teclaDe = (midi: number) => { for (const [codigo, st] of SEMITOM) if (BASE + st === midi) return rotuloDoCodigo(codigo); return null; };

export function Laminas({ ini, fim, timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota });
  const [base, setBase] = useState(() => Math.min(Math.max(48, Math.ceil(ini / 12) * 12), Math.floor(fim / 12) * 12 - 12)); BASE = base;
  const e = useRef({ soando: new Map<number, number>(), base, ini, fim }); Object.assign(e.current, { base, ini, fim });
  /** uma batida de baqueta: a lâmina soa e morre sozinha */
  const bate = (m: number, forca = 0.85) => {
    const s = e.current; if (m < s.ini || m > s.fim) return;
    window.clearTimeout(s.soando.get(m)); toca.desliga(m); toca.liga(m, forca);
    s.soando.set(m, window.setTimeout(() => { toca.desliga(m); s.soando.delete(m); }, 1500));
  };
  useEffect(() => () => { for (const t of e.current.soando.values()) window.clearTimeout(t); }, []);
  useTeclas((c) => {
    const s = e.current;
    if (c === 'ArrowLeft' || c === 'ArrowRight') { const nova = s.base + (c === 'ArrowLeft' ? -12 : 12); if (nova >= Math.floor(s.ini / 12) * 12 && nova + 12 <= s.fim) setBase(nova); return true; }
    const st = SEMITOM.get(c); if (st === undefined) return false; bate(s.base + st); return true;
  }, () => {});

  const geo = geometria(ini, fim), notas: number[] = []; for (let m = ini; m <= fim; m++) notas.push(m);
  return (
    <div className="laminas">
      {notas.map((m) => {
        const preta = PRETA[((m % 12) + 12) % 12], [a, b] = geo.x(m), sobe = (m - ini) / Math.max(1, fim - ini);      // quanto mais agudo, mais curta a lâmina
        return (
          <div key={m} className={`lamina ${preta ? 'cima' : 'baixo'} ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`}
            style={{ left: `${(a + (preta ? -0.1 : 0.07) * (b - a)) * 100}%`, width: `${(b - a) * (preta ? 1.2 : 0.86) * 100}%`, height: `${(preta ? 40 : 52) - sobe * 14}%`, ...(acesas?.get(m) ? { '--cor': acesas.get(m) } : {}) } as React.CSSProperties}
            onPointerDown={(ev) => { ev.preventDefault(); ev.currentTarget.releasePointerCapture?.(ev.pointerId); const r = ev.currentTarget.getBoundingClientRect(); bate(m, 0.55 + 0.45 * Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height))); }}
            onPointerEnter={(ev) => { if (ev.buttons) bate(m, 0.7); }}>
            <span className="letra">{teclaDe(m)}</span><b>{nome(m)}</b>
          </div>
        );
      })}
    </div>
  );
}

export const laminas: Frontend = {
  id: 'laminas', nome: 'Lâminas', sobre: 'marimba, xilofone, kalimba, harpa', Tela: Laminas, padrao: 'marimba',
  timbres: ['marimba', 'xilofone', 'vibrafone', 'kalimba', 'harpa', 'caixinha', 'handpan', 'aco', 'sino', 'cravo', 'pluck', 'piano', 'rhodes', 'timpano', 'amostra'],
  faixa: (lo, hi) => (hi - lo > 48 ? [48, 84] : [lo, hi]),
  geometria(ini, fim) {
    const geo = geometria(ini, fim), notas: number[] = []; for (let m = ini; m <= fim; m++) notas.push(m);
    return { notas, raia: (m) => (m < ini || m > fim ? null : geo.x(m)), dobra: dobraNaFaixa(ini, fim), rotulo: teclaDe, escura: (m) => PRETA[((m % 12) + 12) % 12], marca: (m) => m % 12 === 0 };
  },
  dica: 'Bate nas lâminas com o mouse ou o dedo; embaixo da lâmina sai mais forte. Segura o botão e arrasta por cima delas pra fazer a varrida (glissando). No teclado valem as teclas do piano, e as setas ← → mudam a oitava.',
};
