// O contrato de instrumento de tela: toda cara de tocar (teclado, pads, braço, pad XY, grade) fala com o som e com o
// Palco do mesmo jeito. Três recados saem do instrumento: nota ligou (com força), nota desligou, e um valor contínuo
// (bend, filtro, volume). E ele declara a própria geometria: em que raia da tela mora cada nota, pro Palco fazer as
// notas caírem em cima dele. Instrumento novo: um componente que recebe PropsDeTela + uma entrada em frontends.ts.
import { useEffect, useRef, useState, useSyncExternalStore, type ComponentType } from 'react';
import { motor, type Continuo, type InstId } from './motor';
import { PRETA } from './teoria';

/** começo e fim de uma raia, em fração da largura da tela (0 a 1) */
export type Raia = [number, number];

export type Geometria = {
  /** as notas que o instrumento toca, da esquerda pra direita */
  notas: number[];
  raia(midi: number): Raia | null;
  /** traz qualquer nota de uma partitura pra uma nota que o instrumento tem (outra oitava, outra casa, outro pad) */
  dobra(midi: number): number;
  /** o que escrever na nota que cai: a tecla do computador, a casa do braço… */
  rotulo(midi: number): string | null;
  /** raia mais escura (as teclas pretas) e raia com risco (cada Dó) */
  escura?(midi: number): boolean;
  marca?(midi: number): boolean;
};

export type PropsDeTela = {
  ini: number; fim: number; timbre: InstId;
  /** notas que a música está tocando agora, com a cor da trilha */
  acesas?: Map<number, string>;
  alvo?: number[]; feitas?: number[];
  aoNota?: (midi: number, apertou: boolean) => void;
  /** andamento da música aberta, pra quem toca em loop (a grade) */
  bpm?: number;
};

export const FRONTEND_IDS = ['teclado', 'orgao', 'pads', 'bateria', 'braco', 'harpa', 'laminas', 'kalimba', 'handpan', 'sanfona', 'sopro', 'arco', 'voz', 'xy', 'grade', 'decks'] as const;
export type FrontendId = (typeof FRONTEND_IDS)[number];
export type Frontend = {
  id: FrontendId; nome: string; sobre: string;
  Tela: ComponentType<PropsDeTela>;
  /** controles próprios que entram na barra do Palco */
  Barra?: ComponentType;
  /** null = não dá pra tocar junto com as notas caindo (a grade toca em loop) */
  geometria(ini: number, fim: number, timbre: InstId): Geometria | null;
  /** a faixa de notas que o instrumento mostra, dada a faixa que a música pede */
  faixa?(lo: number, hi: number): [number, number];
  /** os timbres que fazem sentido nele (sem isso, todos) e o que vem escolhido */
  timbres?: InstId[]; padrao: InstId;
  /** a frase da Lied explicando como se toca */
  dica: string;
};

export const dobraNaFaixa = (ini: number, fim: number) => (m: number) => { while (m < ini) m += 12; while (m > fim) m -= 12; return m; };

/** raias de largura igual, uma por semitom (pad XY, arco): as notas pretas ficam mais escuras e cada Dó tem um risco */
export function geometriaCromatica(ini: number, fim: number): Geometria {
  const notas: number[] = [], N = fim - ini + 1; for (let m = ini; m <= fim; m++) notas.push(m);
  return { notas, raia: (m) => (m < ini || m > fim ? null : [(m - ini) / N, (m - ini + 1) / N]), dobra: dobraNaFaixa(ini, fim), rotulo: () => null, escura: (m) => PRETA[((m % 12) + 12) % 12], marca: (m) => m % 12 === 0 };
}

export type Tocador = {
  liga(midi: number, forca?: number, som?: boolean): void;
  desliga(midi: number): void;
  /** a mesma voz passou a valer outra nota (um deslize): avisa o jogo, sem tocar de novo */
  desliza(de: number, para: number): void;
  continuo(qual: Continuo, valor: number): void;
  tudo(): void;
  apertadas: ReadonlySet<number>;
};

/** o caminho único do instrumento pro som: guarda o que está apertado, solta tudo ao sair e avisa o Palco (aoNota) */
export function useTocador(p: { timbre: InstId; transpor?: number; aoNota?: (midi: number, apertou: boolean) => void }): Tocador {
  const atual = useRef(p); atual.current = p;
  const soltar = useRef(new Map<number, () => void>());
  const [apertadas, setApertadas] = useState<ReadonlySet<number>>(new Set());
  const api = useRef<Omit<Tocador, 'apertadas'> | null>(null);
  if (!api.current) {
    const marca = () => setApertadas(new Set(soltar.current.keys()));
    const liga = (midi: number, forca = 0.8, som = true) => {
      if (soltar.current.has(midi)) return;
      soltar.current.set(midi, som ? motor.apertar(atual.current.timbre, midi + (atual.current.transpor ?? 0), forca) : () => {});
      marca(); atual.current.aoNota?.(midi, true);
    };
    const desliga = (midi: number) => { const f = soltar.current.get(midi); if (!f) return; f(); soltar.current.delete(midi); marca(); atual.current.aoNota?.(midi, false); };
    const desliza = (de: number, para: number) => {
      const f = soltar.current.get(de); if (!f || de === para || soltar.current.has(para)) return;
      soltar.current.delete(de); soltar.current.set(para, f); marca(); atual.current.aoNota?.(de, false); atual.current.aoNota?.(para, true);
    };
    api.current = { liga, desliga, desliza, continuo: (q, v) => motor.continuo(q, v), tudo: () => { for (const m of [...soltar.current.keys()]) desliga(m); } };
  }
  useEffect(() => () => { for (const f of soltar.current.values()) f(); soltar.current.clear(); motor.continuo('bend', 0); motor.continuo('filtro', 1); motor.continuo('volume', 1); }, []);
  return { ...api.current, apertadas };
}

// ------------------------------------------------------------ o teclado do computador
const escrevendo = (el: EventTarget | null) => el instanceof HTMLTextAreaElement || (el instanceof HTMLElement && el.isContentEditable)
  || (el instanceof HTMLInputElement && !['range', 'checkbox', 'radio', 'button', 'file'].includes(el.type));
/** só quem está ESCREVENDO fica com as teclas; seletor, controle deslizante e botão com foco não roubam o instrumento */
export const teclaDeFora = (e: KeyboardEvent) => escrevendo(e.target) || e.ctrlKey || e.metaKey || e.altKey;

/** teclas do computador pra um instrumento: desce() devolve true se a tecla é dele; sobe() só vem pra quem desceu */
export function useTeclas(desce: (codigo: string, e: KeyboardEvent) => boolean, sobe: (codigo: string) => void) {
  const f = useRef({ desce, sobe }); f.current = { desce, sobe };
  useEffect(() => {
    const presas = new Set<string>();
    const d = (e: KeyboardEvent) => {
      if (teclaDeFora(e)) return;
      if (e.repeat) { if (presas.has(e.code)) e.preventDefault(); return; }
      if (!f.current.desce(e.code, e)) return;
      e.preventDefault(); presas.add(e.code); if (e.target instanceof HTMLSelectElement) e.target.blur();
    };
    const s = (e: KeyboardEvent) => { if (presas.delete(e.code)) f.current.sobe(e.code); };
    const tudo = () => { for (const c of presas) f.current.sobe(c); presas.clear(); };
    const some = () => { if (document.hidden) tudo(); };
    window.addEventListener('keydown', d); window.addEventListener('keyup', s); window.addEventListener('blur', tudo); document.addEventListener('visibilitychange', some);
    return () => { tudo(); window.removeEventListener('keydown', d); window.removeEventListener('keyup', s); window.removeEventListener('blur', tudo); document.removeEventListener('visibilitychange', some); };
  }, []);
}

const NOMES_DE_TECLA: Record<string, string> = { Minus: '-', Equal: '=', Comma: ',', Period: '.', Slash: '/', Semicolon: ';', Space: 'espaço' };
export const rotuloDoCodigo = (codigo: string) => NOMES_DE_TECLA[codigo] ?? codigo.replace('Digit', '').replace('Key', '');

/** uma escolha da pessoa guardada no navegador, que redesenha quem a usa quando muda */
export function guardado<T extends string>(chave: string, padrao: T, validos: readonly T[]) {
  const ouvintes = new Set<() => void>();
  const ler = (): T => { try { const v = localStorage.getItem(chave) as T | null; return v && validos.includes(v) ? v : padrao; } catch { return padrao; } };
  const por = (v: T) => { try { localStorage.setItem(chave, v); } catch { /* navegação privada: vale só nesta sessão */ } for (const o of ouvintes) o(); };
  const usar = () => useSyncExternalStore((o) => { ouvintes.add(o); return () => { ouvintes.delete(o); }; }, ler);
  return { ler, por, usar };
}
