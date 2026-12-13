// O teclado: até 61 teclas (Dó2 a Dó7), tocadas com o mouse, o dedo ou o teclado do computador.
// O mapa de teclas é o dos sites de piano virtual: 1234567890 qwertyuiop asdfghjkl zxcvbnm são as teclas BRANCAS,
// em ordem, a partir do Dó2; com Shift, a tecla preta logo à direita. A barra de espaço é o pedal.
import { useEffect, useRef, useState } from 'react';
import { guardado, teclaDeFora, useTocador, type Frontend, type Geometria, type PropsDeTela, type Tocador, dobraNaFaixa } from './instrumento';
import { motor } from './motor';
import { PRETA, nome } from './teoria';

const CODIGOS = ['Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'Digit6', 'Digit7', 'Digit8', 'Digit9', 'Digit0',
  'KeyQ', 'KeyW', 'KeyE', 'KeyR', 'KeyT', 'KeyY', 'KeyU', 'KeyI', 'KeyO', 'KeyP', 'KeyA', 'KeyS', 'KeyD', 'KeyF', 'KeyG', 'KeyH', 'KeyJ', 'KeyK', 'KeyL',
  'KeyZ', 'KeyX', 'KeyC', 'KeyV', 'KeyB', 'KeyN', 'KeyM'];
const BRANCAS_DESDE_DO2: number[] = []; for (let m = 36; m <= 96; m++) if (!PRETA[m % 12]) BRANCAS_DESDE_DO2.push(m);
const letraDe = (codigo: string) => codigo.replace('Digit', '').replace('Key', '');

// O mapa "em forma de piano" (o dos trackers): duas fileiras de teclas brancas, e as pretas na fileira de cima de cada uma,
// na mesma posição em que ficam no piano. Fileira de baixo (Z X C…) começa no Dó da base; a de cima (Q W E…), uma oitava acima.
const PIANO: [string, number][] = [
  ['KeyZ', 0], ['KeyS', 1], ['KeyX', 2], ['KeyD', 3], ['KeyC', 4], ['KeyV', 5], ['KeyG', 6], ['KeyB', 7], ['KeyH', 8], ['KeyN', 9], ['KeyJ', 10], ['KeyM', 11],
  ['KeyQ', 12], ['Digit2', 13], ['KeyW', 14], ['Digit3', 15], ['KeyE', 16], ['KeyR', 17], ['Digit5', 18], ['KeyT', 19], ['Digit6', 20], ['KeyY', 21], ['Digit7', 22], ['KeyU', 23],
  ['KeyI', 24], ['Digit9', 25], ['KeyO', 26], ['Digit0', 27], ['KeyP', 28],
  ['Comma', 12], ['KeyL', 13], ['Period', 14],
];
/** tecla do computador → semitons acima do Dó da base, no mapa em forma de piano */
export const SEMITOM = new Map(PIANO);
export type Mapa = 'piano' | 'fileira';
type Rotulos = 'ambos' | 'notas' | 'teclas' | 'nada';
const MAPA_G = guardado<Mapa>('beatnator-mapa', 'piano', ['piano', 'fileira']);
const ROTULOS = guardado<Rotulos>('beatnator-rotulos', 'ambos', ['ambos', 'notas', 'teclas', 'nada']);
export const mapaGuardado = MAPA_G.ler;
// o mapa em uso agora (o desenho das notas caindo lê daqui a cada quadro)
let MAPA: Mapa = mapaGuardado(), BASE = 48, FISICO: { get(c: string): string | undefined } | null = null;
const rotuloDe = (codigo: string) => (FISICO?.get(codigo) ?? ({ Comma: ',', Period: '.' } as Record<string, string>)[codigo] ?? letraDe(codigo)).toUpperCase();
/** a tecla do teclado do computador que toca esta nota ("T", "⇧T"), ou null se ela está fora do alcance agora */
export function teclaDe(midi: number): string | null {
  if (MAPA === 'piano') { const c = PIANO.find(([, st]) => BASE + st === midi); return c ? rotuloDe(c[0]) : null; }
  const preta = PRETA[((midi % 12) + 12) % 12], i = BRANCAS_DESDE_DO2.indexOf(preta ? midi - 1 : midi);
  return i < 0 ? null : (preta ? '⇧' : '') + letraDe(CODIGOS[i]);
}

/** onde fica cada tecla, em fração da largura (o desenho das notas caindo usa a mesma conta) */
export function geometria(ini: number, fim: number) {
  const brancas: number[] = []; for (let m = ini; m <= fim; m++) if (!PRETA[m % 12]) brancas.push(m);
  const l = 1 / brancas.length;
  const x = (m: number): [number, number] => {
    if (!PRETA[((m % 12) + 12) % 12]) { const i = brancas.indexOf(m); return [i * l, (i + 1) * l]; }
    const i = brancas.indexOf(m - 1); return [(i + 1) * l - l * 0.3, (i + 1) * l + l * 0.3];
  };
  return { brancas, largura: l, x };
}

/** além do contrato: transpor (semitons somados ao som) e o pedal na barra de espaço */
type Props = PropsDeTela & { transpor?: number; pedal?: boolean };

export function Teclado({ ini = 36, fim = 96, timbre, transpor = 0, acesas, alvo = [], feitas = [], aoNota, pedal = true }: Props) {
  const mapa = MAPA_G.usar(), rotulos = ROTULOS.usar(), toca = useTocador({ timbre, transpor, aoNota });
  const [base, setBase] = useState(() => Math.max(48, Math.ceil(ini / 12) * 12));       // o Dó em que começa a fileira de baixo
  const [, redesenha] = useState(0);
  MAPA = mapa; BASE = base;
  const [pisado, setPisado] = useState(false);
  const porCodigo = useRef(new Map<string, number>());
  const p = useRef({ ini, fim, pedal, mapa, base }); p.current = { ini, fim, pedal, mapa, base };

  const aperta = (m: number, vel = 0.8) => { if (m >= p.current.ini && m <= p.current.fim) toca.liga(m, vel); };
  const solta = (m: number) => toca.desliga(m);

  useEffect(() => {
    const fora = teclaDeFora;
    const soltaTudo = () => { toca.tudo(); porCodigo.current.clear(); motor.pedal(false); setPisado(false); };
    const some = () => { if (document.hidden) soltaTudo(); };
    const desce = (e: KeyboardEvent) => {
      if (fora(e)) return;
      if (e.code === 'Space' && p.current.pedal) { e.preventDefault(); if (!e.repeat) { motor.pedal(true); setPisado(true); } return; }
      if (p.current.mapa === 'piano') {
        if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') {          // as setas mudam a oitava
          e.preventDefault(); if (e.repeat) return; soltaTudo();
          const nova = p.current.base + (e.code === 'ArrowLeft' ? -12 : 12); if (nova >= Math.floor(p.current.ini / 12) * 12 && nova + 12 <= p.current.fim) setBase(nova);
          return;
        }
        const st = SEMITOM.get(e.code); if (st === undefined) return;
        e.preventDefault(); if (e.repeat) return;
        if (e.target instanceof HTMLSelectElement) e.target.blur();
        const presa = porCodigo.current.get(e.code); if (presa !== undefined) solta(presa);
        porCodigo.current.set(e.code, p.current.base + st); aperta(p.current.base + st); return;
      }
      const i = CODIGOS.indexOf(e.code); if (i < 0) return;
      e.preventDefault(); if (e.repeat) return;            // preventDefault: a letra não muda o seletor nem aciona busca do navegador
      if (e.target instanceof HTMLSelectElement) e.target.blur();
      const presa = porCodigo.current.get(e.code); if (presa !== undefined) solta(presa);      // a soltura se perdeu: destrava
      const branca = BRANCAS_DESDE_DO2[i], m = e.shiftKey && PRETA[(branca + 1) % 12] ? branca + 1 : branca;
      porCodigo.current.set(e.code, m); aperta(m);
    };
    const sobe = (e: KeyboardEvent) => {
      if (e.code === 'Space' && p.current.pedal) { motor.pedal(false); setPisado(false); return; }
      const m = porCodigo.current.get(e.code); if (m !== undefined) { porCodigo.current.delete(e.code); solta(m); }
    };
    // as letras de verdade do teclado da pessoa (ABNT2 etc.), quando o navegador conta
    void (navigator as unknown as { keyboard?: { getLayoutMap(): Promise<{ get(c: string): string | undefined }> } }).keyboard?.getLayoutMap().then((m) => { FISICO = m; redesenha((n) => n + 1); }).catch(() => {});
    window.addEventListener('keydown', desce); window.addEventListener('keyup', sobe); window.addEventListener('blur', soltaTudo); document.addEventListener('visibilitychange', some);
    return () => { window.removeEventListener('keydown', desce); window.removeEventListener('keyup', sobe); window.removeEventListener('blur', soltaTudo); document.removeEventListener('visibilitychange', some); motor.pedal(false); };
  }, []);

  const { brancas, largura, x } = geometria(ini, fim);
  const estado = (m: number) => `${toca.apertadas.has(m) ? 'apertada' : ''} ${alvo.includes(m) ? 'alvo' : ''} ${feitas.includes(m) ? 'feita' : ''} ${acesas?.has(m) ? 'acesa' : ''}`;
  const maos = (m: number) => ({
    onPointerDown: (e: React.PointerEvent<HTMLDivElement>) => {
      e.preventDefault(); const r = e.currentTarget.getBoundingClientRect();
      aperta(m, 0.45 + 0.55 * Math.min(1, Math.max(0, (e.clientY - r.top) / r.height)));        // mais embaixo na tecla = mais forte
    },
    onPointerUp: () => solta(m), onPointerLeave: () => solta(m), onPointerCancel: () => solta(m),
  });
  const rotulo = (m: number) => {
    if (rotulos === 'nada') return null;
    const letra = rotulos !== 'notas' && teclaDe(m) ? <span className="letra">{teclaDe(m)}</span> : null;
    const nota = rotulos !== 'teclas' && !PRETA[m % 12] ? <span className={`nota ${m % 12 === 0 ? 'do' : ''}`}>{nome(m)}{m % 12 === 0 ? <sub>{Math.floor(m / 12) - 1}</sub> : null}</span> : null;
    return <>{letra}{nota}</>;
  };
  const cor = (m: number) => (acesas?.get(m) ? ({ '--cor': acesas.get(m) } as React.CSSProperties) : undefined);

  return (
    <div className={`teclado ${pisado ? 'pedal' : ''}`}>
      <div className="feltro" />
      <div className="teclas">
        {brancas.map((m) => <div key={m} className={`tecla branca ${estado(m)}`} style={{ width: `${largura * 100}%`, ...cor(m) }} {...maos(m)}>{rotulo(m)}</div>)}
        {brancas.filter((m) => PRETA[(m + 1) % 12] && m + 1 <= fim).map((m) => {
          const [a, b] = x(m + 1);
          return <div key={m + 1} className={`tecla preta ${estado(m + 1)}`} style={{ left: `${a * 100}%`, width: `${(b - a) * 100}%`, ...cor(m + 1) }} {...maos(m + 1)}>{rotulo(m + 1)}</div>;
        })}
      </div>
    </div>
  );
}

/** as raias de um teclado que não ocupa a largura toda: `lado` é a fração da esquerda tomada por outra coisa (puxadores, baixos) */
export function geometriaDeTeclas(ini: number, fim: number, lado: number, rotulo: (m: number) => string | null): Geometria {
  const geo = geometria(ini, fim), notas: number[] = []; for (let m = ini; m <= fim; m++) notas.push(m);
  return { notas, raia: (m) => { if (m < ini || m > fim) return null; const [a, b] = geo.x(m); return [lado + (1 - lado) * a, lado + (1 - lado) * b]; }, dobra: dobraNaFaixa(ini, fim), rotulo, escura: (m) => PRETA[((m % 12) + 12) % 12], marca: (m) => m % 12 === 0 };
}

/** um teclado simples, sem as teclas do computador: quem usa (órgão, sanfona) decide as teclas e passa o rótulo */
export function Manual({ ini, fim, toca, acesas, rotulo, oitava = 0 }: { ini: number; fim: number; toca: Tocador; acesas?: Map<number, string>; rotulo: (m: number) => string | null; oitava?: number }) {
  const { brancas, largura, x } = geometria(ini, fim);
  const maos = (m: number) => ({ onPointerDown: (e: React.PointerEvent) => { e.preventDefault(); toca.liga(m, 0.8); }, onPointerUp: () => toca.desliga(m), onPointerLeave: () => toca.desliga(m), onPointerCancel: () => toca.desliga(m) });
  const estado = (m: number) => `${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`;
  const cor = (m: number) => (acesas?.get(m) ? ({ '--cor': acesas.get(m) } as React.CSSProperties) : undefined);
  const rot = (m: number) => { const t = rotulo(m); return <>{t ? <span className="letra">{t}</span> : null}{m % 12 === 0 ? <span className="nota do">{nome(m)}<sub>{Math.floor(m / 12) - 1 + oitava}</sub></span> : null}</>; };
  return (
    <div className="teclas">
      {brancas.map((m) => <div key={m} className={`tecla branca ${estado(m)}`} style={{ width: `${largura * 100}%`, ...cor(m) }} {...maos(m)}>{rot(m)}</div>)}
      {brancas.filter((m) => PRETA[(m + 1) % 12] && m + 1 <= fim).map((m) => { const [a, b] = x(m + 1); return <div key={m + 1} className={`tecla preta ${estado(m + 1)}`} style={{ left: `${a * 100}%`, width: `${(b - a) * 100}%`, ...cor(m + 1) }} {...maos(m + 1)}>{rot(m + 1)}</div>; })}
    </div>
  );
}

/** os controles do teclado na barra do Palco: o que vem escrito nas teclas e como o teclado do computador vira piano */
export function BarraDoTeclado() {
  const mapa = MAPA_G.usar(), rotulos = ROTULOS.usar();
  return (
    <>
      <label>Nas teclas<select value={rotulos} onChange={(x) => ROTULOS.por(x.target.value as Rotulos)}><option value="ambos">letra + nota</option><option value="notas">nome das notas</option><option value="teclas">letras do teclado</option><option value="nada">nada</option></select></label>
      <label title="Em forma de piano: Z X C V B N M são as brancas e S D G H J as pretas; Q W E R T Y U fazem a oitava de cima, com 2 3 5 6 7 de pretas. As setas ← → mudam a oitava.">Teclado do PC<select value={mapa} onChange={(x) => { MAPA_G.por(x.target.value as Mapa); x.target.blur(); }}>
        <option value="piano">em forma de piano</option><option value="fileira">fileira única (36 teclas)</option></select></label>
    </>
  );
}

/** o teclado como instrumento de tela: a primeira implementação do contrato */
export const teclado: Frontend = {
  id: 'teclado', nome: 'Teclado', sobre: 'piano, órgão e sintetizador', Tela: Teclado, Barra: BarraDoTeclado, padrao: 'piano',
  geometria(ini, fim): Geometria {
    const geo = geometria(ini, fim), notas: number[] = []; for (let m = ini; m <= fim; m++) notas.push(m);
    return { notas, raia: (m) => (m < ini || m > fim ? null : geo.x(m)), dobra: dobraNaFaixa(ini, fim), rotulo: teclaDe, escura: (m) => PRETA[((m % 12) + 12) % 12], marca: (m) => m % 12 === 0 };
  },
  dica: 'No teclado do computador, Z X C V são as brancas e S D G as pretas, como num piano; as setas ← → mudam a oitava e o espaço é o pedal.',
};
