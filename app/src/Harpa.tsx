// A harpa: uma corda por nota da escala (como na harpa de verdade, que não tem os sustenidos soltos: quem muda o tom são
// os pedais, aqui o seletor "Tom"). As cordas de Dó são vermelhas e as de Fá são escuras, pra mão se achar. Passar o dedo
// por cima das cordas com o botão apertado é o glissando, a marca do instrumento.
// Teclado do computador: cada fileira é uma oitava, corda por corda: Z X C V B N M, depois A S D F G H J, Q W E R T Y U e 1 a 7.
import { useEffect, useRef } from 'react';
import { dobraNaFaixa, guardado, rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { NOMES, nome } from './teoria';

const TONS = ['0', '7', '2', '9', '4', '5', '10', '3'] as const;      // Dó, Sol, Ré, Lá, Mi, Fá, Si♭, Mi♭ (a nota de partida, em semitons)
const TOM = guardado<(typeof TONS)[number]>('beatnator-harpa', '0', TONS);
const MAIOR = [0, 2, 4, 5, 7, 9, 11];
const FILEIRAS = ['KeyZ', 'KeyX', 'KeyC', 'KeyV', 'KeyB', 'KeyN', 'KeyM', 'KeyA', 'KeyS', 'KeyD', 'KeyF', 'KeyG', 'KeyH', 'KeyJ', 'KeyQ', 'KeyW', 'KeyE', 'KeyR', 'KeyT', 'KeyY', 'KeyU', 'Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'Digit6', 'Digit7'];
const naEscala = (m: number) => MAIOR.includes((((m - Number(TOM.ler())) % 12) + 12) % 12);
const cordasDe = (ini: number, fim: number) => { const c: number[] = []; for (let m = ini; m <= fim; m++) if (naEscala(m)) c.push(m); return c; };
/** a primeira corda que as teclas alcançam: a primeira tônica, pra fileira Z começar na nota do tom */
const primeira = (cordas: number[]) => Math.max(0, cordas.findIndex((m) => (((m - Number(TOM.ler())) % 12) + 12) % 12 === 0));
const teclaDe = (cordas: number[], m: number) => { const k = cordas.indexOf(m) - primeira(cordas); return k >= 0 && k < FILEIRAS.length ? rotuloDoCodigo(FILEIRAS[k]) : null; };

export function Harpa({ ini, fim, timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota }); TOM.usar();
  const cordas = cordasDe(ini, fim);
  const e = useRef({ soando: new Map<number, number>(), cordas }); e.current.cordas = cordas;
  const belisca = (m: number, forca = 0.8) => {
    const s = e.current; window.clearTimeout(s.soando.get(m)); toca.desliga(m); toca.liga(m, forca);
    s.soando.set(m, window.setTimeout(() => { toca.desliga(m); s.soando.delete(m); }, 2600));
  };
  useEffect(() => () => { for (const t of e.current.soando.values()) window.clearTimeout(t); }, []);
  useTeclas((c) => { const k = FILEIRAS.indexOf(c), s = e.current, m = s.cordas[primeira(s.cordas) + k]; if (k < 0 || m === undefined) return false; belisca(m); return true; }, () => {});
  return (
    <div className="harpa">
      {cordas.map((m, i) => {
        const pc = ((m % 12) + 12) % 12, sobe = i / Math.max(1, cordas.length - 1);
        return (
          <div key={m} className={`corda ${pc === 0 ? 'do' : pc === 5 ? 'fa' : ''} ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`}
            style={{ '--topo': `${4 + 52 * sobe * sobe}%`, '--grossura': `${3.2 - 2 * sobe}px`, ...(acesas?.get(m) ? { '--cor': acesas.get(m) } : {}) } as React.CSSProperties}
            onPointerDown={(ev) => { ev.preventDefault(); ev.currentTarget.releasePointerCapture?.(ev.pointerId); belisca(m, 0.85); }}
            onPointerEnter={(ev) => { if (ev.buttons) belisca(m, 0.7); }}>
            <i /><span className="letra">{teclaDe(cordas, m)}</span><b>{nome(m)}</b>
          </div>
        );
      })}
    </div>
  );
}

function BarraDaHarpa() {
  const v = TOM.usar();
  return <label title="Na harpa as cordas são só as notas do tom; os pedais mudam o tom. Uma nota fora dele cai na corda logo abaixo.">Tom<select value={v} onChange={(x) => { TOM.por(x.target.value as (typeof TONS)[number]); x.target.blur(); }}>{TONS.map((t) => <option key={t} value={t}>{NOMES[Number(t)]} maior</option>)}</select></label>;
}

export const harpa: Frontend = {
  id: 'harpa', nome: 'Harpa', sobre: 'cordas da escala e glissando', Tela: Harpa, Barra: BarraDaHarpa, padrao: 'harpa',
  timbres: ['harpa', 'cravo', 'kalimba', 'pluck', 'piano', 'sino', 'caixinha', 'vibrafone', 'marimba', 'rhodes', 'amostra'],
  faixa: (lo, hi) => (hi - lo > 48 ? [43, 91] : [lo, hi]),
  geometria(ini, fim) {
    // lê o tom na hora de usar: trocar de tom muda as cordas sem precisar redesenhar o Palco
    const i = (m: number) => cordasDe(ini, fim).indexOf(m), n = () => cordasDe(ini, fim).length, faixa = dobraNaFaixa(ini, fim);
    return {
      get notas() { return cordasDe(ini, fim); }, raia: (m) => (i(m) < 0 ? null : [i(m) / n(), (i(m) + 1) / n()]),
      dobra: (m) => { const d = faixa(m); return naEscala(d) ? d : d - 1 >= ini ? d - 1 : d + 1; },      // fora do tom: a corda logo abaixo
      rotulo: (m) => teclaDe(cordasDe(ini, fim), m), marca: (m) => (((m - Number(TOM.ler())) % 12) + 12) % 12 === 0,
    };
  },
  dica: 'Cada corda é uma nota do tom escolhido; as vermelhas são Dó. Belisca com o mouse, ou segura o botão e passa por cima das cordas pra fazer o glissando. No teclado, cada fileira é uma oitava: Z a M, A a J, Q a U e 1 a 7.',
};
