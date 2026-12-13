// O braço de violão/guitarra/baixo, de pé: as 6 cordas são 6 raias (da mais grave, à esquerda, à mais aguda), e as
// casas descem a partir da pestana. Assim as notas do Palco caem em cima da corda certa, como uma tablatura caindo.
// Três jeitos de tocar: (1) uma casa de cada vez, clicando ou pelas teclas, e arrastando pro lado a nota entorta (bend);
// (2) escolher um acorde e ele já rasga as cordas; (3) arrastar o dedo pela boca, atravessando as cordas, é o rasgueado.
// Teclado do computador: 1–6 são as cordas soltas; Q–Y a casa 1; A–H a casa 2; Z–N a casa 3 (com Shift, a casa 4).
// Os acordes ficam na mão direita: 7 8 9 0 e U I O P.
import { useEffect, useRef, useState } from 'react';
import { dobraNaFaixa, rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { nome } from './teoria';

const ABERTAS = [40, 45, 50, 55, 59, 64], CASAS = 5, GRAVE = 40, AGUDO = 64 + CASAS - 1;      // Mi Lá Ré Sol Si Mi; casas 0 a 4
const FILEIRAS = [['Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'Digit6'], ['KeyQ', 'KeyW', 'KeyE', 'KeyR', 'KeyT', 'KeyY'], ['KeyA', 'KeyS', 'KeyD', 'KeyF', 'KeyG', 'KeyH'], ['KeyZ', 'KeyX', 'KeyC', 'KeyV', 'KeyB', 'KeyN']];
const TECLAS_DE_ACORDE = ['Digit7', 'Digit8', 'Digit9', 'Digit0', 'KeyU', 'KeyI', 'KeyO', 'KeyP'];
/** a casa de cada corda, da mais grave à mais aguda; −1 = corda que não soa */
const ACORDES: { nome: string; casas: number[] }[] = [
  { nome: 'Mi m', casas: [0, 2, 2, 0, 0, 0] }, { nome: 'Sol', casas: [3, 2, 0, 0, 0, 3] }, { nome: 'Ré', casas: [-1, -1, 0, 2, 3, 2] }, { nome: 'Dó', casas: [-1, 3, 2, 0, 1, 0] },
  { nome: 'Lá m', casas: [-1, 0, 2, 2, 1, 0] }, { nome: 'Lá', casas: [-1, 0, 2, 2, 2, 0] }, { nome: 'Mi', casas: [0, 2, 2, 1, 0, 0] }, { nome: 'Ré m', casas: [-1, -1, 0, 2, 3, 1] },
];
/** em que corda uma nota é tocada aqui: a mais aguda que alcança (dá sempre uma casa de 0 a 4) */
const cordaDe = (midi: number) => { let s = 0; for (let i = 0; i < 6; i++) if (ABERTAS[i] <= midi) s = i; return s; };
const teclaDaCasa = (corda: number, casa: number) => (casa === 4 ? `⇧${rotuloDoCodigo(FILEIRAS[3][corda])}` : rotuloDoCodigo(FILEIRAS[casa][corda]));

export function Braco({ timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota });
  const [acorde, setAcorde] = useState(0);
  const e = useRef({ acorde, soando: [] as ({ midi: number; fim: number } | null)[], teclas: new Map<string, number>(), ultima: -1 });
  e.current.acorde = acorde;

  /** belisca uma corda: o que soava nela para, e a nota nova morre sozinha depois de um tempo, como corda de verdade */
  const belisca = (corda: number, casa: number, forca = 0.8) => {
    const s = e.current, antes = s.soando[corda]; if (antes) { window.clearTimeout(antes.fim); toca.desliga(antes.midi); }
    const midi = ABERTAS[corda] + casa; toca.desliga(midi); toca.liga(midi, forca);
    s.soando[corda] = { midi, fim: window.setTimeout(() => { toca.desliga(midi); s.soando[corda] = null; }, 1800) };
  };
  /** rasga o acorde: as cordas uma depois da outra, bem rápido (pra baixo = da grave pra aguda) */
  const rasga = (qual: number, praBaixo = true) => {
    const casas = ACORDES[qual].casas, ordem = praBaixo ? [0, 1, 2, 3, 4, 5] : [5, 4, 3, 2, 1, 0];
    ordem.filter((c) => casas[c] >= 0).forEach((c, i) => window.setTimeout(() => belisca(c, casas[c], 0.75), i * 16));
  };
  useEffect(() => () => { for (const x of e.current.soando) if (x) window.clearTimeout(x.fim); }, []);

  useTeclas((c, ev) => {
    const a = TECLAS_DE_ACORDE.indexOf(c); if (a >= 0) { setAcorde(a); rasga(a, !ev.shiftKey); return true; }
    for (let casa = 0; casa < 4; casa++) { const corda = FILEIRAS[casa].indexOf(c); if (corda < 0) continue; const midi = ABERTAS[corda] + (casa === 3 && ev.shiftKey ? 4 : casa); e.current.teclas.set(c, midi); toca.liga(midi, 0.85); return true; }
    return false;
  }, (c) => { const m = e.current.teclas.get(c); if (m !== undefined) { e.current.teclas.delete(c); toca.desliga(m); } });

  const cordaEm = (ev: React.PointerEvent<HTMLDivElement>) => { const r = ev.currentTarget.getBoundingClientRect(); return Math.max(0, Math.min(5, Math.floor(((ev.clientX - r.left) / r.width) * 6))); };
  const passa = (ev: React.PointerEvent<HTMLDivElement>, comeco: boolean) => {      // o dedo na boca: cada corda atravessada soa
    const s = e.current, c = cordaEm(ev), casas = ACORDES[s.acorde].casas;
    if (comeco) s.ultima = -1; else if (s.ultima < 0 || c === s.ultima) return;
    const de = s.ultima < 0 ? c : s.ultima + Math.sign(c - s.ultima), passo = c >= de ? 1 : -1;
    for (let k = de; k !== c + passo; k += passo) if (casas[k] >= 0) belisca(k, casas[k], 0.8);
    s.ultima = c;
  };
  return (
    <div className="braco">
      <div className="casas">
        {Array.from({ length: CASAS }, (_, casa) => ABERTAS.map((aberta, corda) => {
          const m = aberta + casa, dona = cordaDe(m) === corda, noAcorde = ACORDES[acorde].casas[corda] === casa;
          return (
            <div key={`${corda}-${casa}`} className={`casa ${casa === 0 ? 'solta' : ''} ${toca.apertadas.has(m) && (dona || e.current.soando[corda]?.midi === m) ? 'apertada' : ''} ${dona && acesas?.has(m) ? 'acesa' : ''} ${noAcorde ? 'dedo' : ''}`}
              style={{ '--grossura': `${4 - corda * 0.5}px`, ...(dona && acesas?.get(m) ? { '--cor': acesas.get(m) } : {}) } as React.CSSProperties}
              onPointerDown={(ev) => { ev.preventDefault(); ev.currentTarget.setPointerCapture(ev.pointerId); ev.currentTarget.dataset.x = String(ev.clientX); toca.liga(m, 0.85); }}
              onPointerMove={(ev) => { const x0 = ev.currentTarget.dataset.x; if (x0 === undefined) return; toca.continuo('bend', Math.min(2, (Math.abs(ev.clientX - Number(x0)) / ev.currentTarget.clientWidth) * 4)); }}
              onPointerUp={(ev) => { delete ev.currentTarget.dataset.x; toca.desliga(m); toca.continuo('bend', 0); }}
              onPointerCancel={(ev) => { delete ev.currentTarget.dataset.x; toca.desliga(m); toca.continuo('bend', 0); }}>
              <i /><b>{nome(aberta + casa)}</b><span className="letra">{teclaDaCasa(corda, casa)}</span>
            </div>
          );
        }))}
      </div>
      <div className="boca" title="Arrasta atravessando as cordas pra rasgar o acorde escolhido"
        onPointerDown={(ev) => { ev.preventDefault(); ev.currentTarget.setPointerCapture(ev.pointerId); passa(ev, true); }}
        onPointerMove={(ev) => { if (ev.buttons || ev.pointerType === 'touch') passa(ev, false); }}>
        {ABERTAS.map((_, corda) => <i key={corda} style={{ '--grossura': `${4 - corda * 0.5}px` } as React.CSSProperties} />)}
        <span>rasga aqui ↔</span>
      </div>
      <div className="acordes-braco">
        {ACORDES.map((a, i) => <button key={a.nome} className={i === acorde ? 'ativa' : ''} onPointerDown={(ev) => { ev.preventDefault(); setAcorde(i); rasga(i, !ev.shiftKey); }}>{a.nome}<kbd>{rotuloDoCodigo(TECLAS_DE_ACORDE[i])}</kbd></button>)}
      </div>
    </div>
  );
}

export const braco: Frontend = {
  id: 'braco', nome: 'Braço', sobre: 'violão, guitarra e baixo', Tela: Braco, padrao: 'guitarra',
  timbres: ['guitarra', 'solo', 'pluck', 'piano', 'rhodes', 'sino', 'baixo', 'reese', 'sub', 'b808', 'acid', 'supersaw', 'chip', 'arco', 'orgao', 'harpa', 'cravo', 'kalimba', 'amostra'],
  faixa: () => [GRAVE, AGUDO],
  geometria() {
    const notas: number[] = []; for (let m = GRAVE; m <= AGUDO; m++) notas.push(m);
    return {
      notas, raia: (m) => (m < GRAVE || m > AGUDO ? null : [cordaDe(m) / 6, (cordaDe(m) + 1) / 6]), dobra: dobraNaFaixa(GRAVE, AGUDO),
      rotulo: (m) => { const c = cordaDe(m); return `casa ${m - ABERTAS[c]} · ${teclaDaCasa(c, m - ABERTAS[c])}`; },
      marca: (m) => ABERTAS.includes(m),
    };
  },
  dica: 'Cada coluna é uma corda, da mais grave à mais aguda, e as casas descem. Clica numa casa e arrasta pro lado pra entortar a nota. Os acordes ficam embaixo (teclas 7 8 9 0 e U I O P), e arrastar pela boca rasga as cordas.',
};
