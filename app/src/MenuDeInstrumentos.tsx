// A escolha de instrumento: um trilho de ícones ao lado do palco, que abre com os nomes quando o mouse passa (o desenho
// segue o menu lateral do KOFstation), e um menu rápido no botão direito, com os instrumentos e os sons lado a lado.
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { FRONTENDS, frontend } from './frontends';
import type { FrontendId } from './instrumento';
import { FAMILIAS, INSTRUMENTOS, type InstId } from './motor';

const svg = (...filhos: ReactNode[]) => <svg viewBox="0 0 24 24" aria-hidden="true">{filhos.map((f, i) => <g key={i}>{f}</g>)}</svg>;
/** um desenho de traço pra cada instrumento de tela */
export const ICONES: Record<FrontendId, ReactNode> = {
  teclado: svg(<rect x="3" y="6" width="18" height="12" rx="1.5" />, <path d="M7.5 6v12M12 6v12M16.5 6v12" />, <path className="cheio" d="M6.6 6h1.8v6H6.6zM11.1 6h1.8v6h-1.8zM15.6 6h1.8v6h-1.8z" />),
  pads: svg(<rect x="3.5" y="3.5" width="7" height="7" rx="1.6" />, <rect x="13.5" y="3.5" width="7" height="7" rx="1.6" className="cheio" />, <rect x="3.5" y="13.5" width="7" height="7" rx="1.6" />, <rect x="13.5" y="13.5" width="7" height="7" rx="1.6" />),
  bateria: svg(<ellipse cx="12" cy="11" rx="7" ry="3" />, <path d="M5 11v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6" />, <path d="M4 3l6 6M20 3l-6 6" />),
  braco: svg(<circle cx="8.5" cy="15.5" r="5" />, <circle cx="8.5" cy="15.5" r="1.4" className="cheio" />, <path d="M12 12l7.5-7.5M18 3l3 3" />),
  harpa: svg(<path d="M6 21V4c5 0 12 2 13 9L8 21z" />, <path d="M9 6.5v13.5M12 8v10M15 10v6" />),
  laminas: svg(<path d="M4 5h3v15H4zM8.7 6h3v13h-3zM13.4 7h3v11h-3zM18 8h3v9h-3z" />),
  kalimba: svg(<rect x="4" y="3" width="16" height="18" rx="4" />, <path d="M8 3v9M10.7 3v12M13.3 3v12M16 3v9" />, <circle cx="12" cy="18" r="1" className="cheio" />),
  handpan: svg(<ellipse cx="12" cy="12" rx="9.5" ry="6.5" />, <ellipse cx="12" cy="11.5" rx="2.6" ry="1.6" className="cheio" />, <path d="M5.6 11.2h1.6M16.8 11.2h1.6M8 14.9h1.6M14.4 14.9h1.6M8.6 8.2h1.4M14 8.2h1.4" />),
  orgao: svg(<path d="M4 21V9M8 21V5M12 21V3M16 21V5M20 21V9" />, <path d="M3 21h18" />, <path d="M4 12h0M8 9h0M12 7h0M16 9h0M20 12h0" />),
  sanfona: svg(<rect x="2.5" y="5" width="5" height="14" rx="1.2" />, <rect x="16.5" y="5" width="5" height="14" rx="1.2" />, <path d="M7.5 6l3 2-3 2 3 2-3 2 3 2-3 2M16.5 6l-3 2 3 2-3 2 3 2-3 2 3 2" />),
  sopro: svg(<path d="M3.5 17.5L17 4l3 3L6.5 20.5z" />, <path d="M9.5 14.5h0M12 12h0M14.5 9.5h0" strokeWidth="2.4" />, <path d="M3.5 17.5l-1 3 4-0" />),
  voz: svg(<rect x="9" y="3" width="6" height="11" rx="3" />, <path d="M5.5 11.5a6.5 6.5 0 0013 0M12 18v3M8.5 21h7" />),
  decks: svg(<circle cx="11" cy="13" r="8" />, <circle cx="11" cy="13" r="2" className="cheio" />, <path d="M21 3v7l-4.5 4.5" />),
  arco: svg(<path d="M4 20L20 4" />, <path d="M4 20c1-7 6-13 16-16" />, <path d="M3 21l2-2" />),
  xy: svg(<rect x="3.5" y="3.5" width="17" height="17" rx="2.5" />, <path d="M3.5 14.5h17M9 3.5v17" opacity=".45" />, <circle cx="9" cy="14.5" r="2.2" className="cheio" />),
  grade: svg(...[5, 12, 19].flatMap((y, l) => [5, 12, 19].map((x, c) => <circle key={`${l}${c}`} cx={x} cy={y} r="2.1" className={(l + c) % 2 === 0 ? 'cheio' : ''} />))),
};

export function Trilho({ atual, trocar }: { atual: FrontendId; trocar: (id: FrontendId) => void }) {
  return (
    <nav className="trilho" aria-label="instrumentos">
      <div className="trilho-itens">
        {FRONTENDS.map((f) => (
          <button key={f.id} className={f.id === atual ? 'ativo' : ''} title={`${f.nome}: ${f.sobre}`} onClick={(e) => { trocar(f.id); e.currentTarget.blur(); }}>
            <i>{ICONES[f.id]}</i><span>{f.nome}</span>
          </button>
        ))}
        <small>botão direito abre o menu geral</small>
      </div>
    </nav>
  );
}

export type Acao = { nome: string; feito: () => void; ativo?: boolean; forte?: boolean; dica?: string };
export type GrupoDePartituras = { nome: string; itens: { id: string; nome: string }[] };
/** o que o menu geral mostra além de instrumento e som: os comandos da tela, as partituras e as abas do programa */
export type Geral = { acoes: Acao[]; abas?: Acao[]; partituras?: GrupoDePartituras[]; partitura?: string; abrirPartitura?: (id: string) => void };

/** fecha ao clicar fora ou apertar Esc, e não deixa o menu sair da janela */
function useMenu(x: number, y: number, fechar: () => void, muda?: unknown) {
  const raiz = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState({ left: x, top: y });
  useLayoutEffect(() => { const r = raiz.current!.getBoundingClientRect(); setPos({ left: Math.max(8, Math.min(x, innerWidth - r.width - 8)), top: Math.max(8, Math.min(y, innerHeight - r.height - 8)) }); }, [x, y, muda]);
  useEffect(() => {
    const fora = (e: Event) => { if (!raiz.current?.contains(e.target as Node)) fechar(); };
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') fechar(); };
    addEventListener('pointerdown', fora, true); addEventListener('keydown', esc);
    return () => { removeEventListener('pointerdown', fora, true); removeEventListener('keydown', esc); };
  }, []);
  return { raiz, pos };
}
const Fila = ({ titulo, itens, fechar }: { titulo?: string; itens: Acao[]; fechar: () => void }) => (
  <div className="fila-de-acoes">{titulo ? <h5>{titulo}</h5> : null}{itens.map((a) => <button key={a.nome} role="menuitem" title={a.dica} className={`${a.ativo ? 'ativo' : ''} ${a.forte ? 'tocar' : ''}`} onClick={() => { a.feito(); fechar(); }}>{a.nome}</button>)}</div>
);

/** o menu do botão direito nas telas que não têm instrumento: só os comandos e as abas */
export function MenuDeAbas({ x, y, geral, fechar }: { x: number; y: number; geral: Geral; fechar: () => void }) {
  const { raiz, pos } = useMenu(x, y, fechar);
  return (
    <div className="menu-rapido so-abas" ref={raiz} style={pos} role="menu" onContextMenu={(e) => e.preventDefault()}>
      <div className="topo">{geral.acoes.length ? <Fila itens={geral.acoes} fechar={fechar} /> : null}{geral.abas ? <Fila titulo="Ir para" itens={geral.abas} fechar={fechar} /> : null}</div>
    </div>
  );
}

/** o menu geral do Palco, no botão direito: comandos da música, abas, partitura, instrumento (o menu fica aberto pra
 *  escolher o som) e som (fecha) */
export function MenuRapido({ x, y, atual, som, trocar, trocarSom, fechar, geral }: { x: number; y: number; atual: FrontendId; som: InstId; trocar: (id: FrontendId) => void; trocarSom: (id: InstId) => void; fechar: () => void; geral?: Geral }) {
  const F = frontend(atual), { raiz, pos } = useMenu(x, y, fechar, atual);
  return (
    <div className={`menu-rapido ${geral?.partituras ? 'com-partituras' : ''}`} ref={raiz} style={pos} role="menu" onContextMenu={(e) => e.preventDefault()}>
      {geral && <div className="topo">{geral.acoes.length ? <Fila itens={geral.acoes} fechar={fechar} /> : null}{geral.abas ? <Fila titulo="Ir para" itens={geral.abas} fechar={fechar} /> : null}</div>}
      {geral?.partituras && (
        <section className="partituras">
          <h4>Partitura</h4>
          {geral.partituras.map((g) => <div key={g.nome} className="familia"><h5>{g.nome}</h5><div className="lista">{g.itens.map((p) => <button key={p.id} role="menuitem" className={p.id === geral.partitura ? 'ativo' : ''} onClick={() => { geral.abrirPartitura?.(p.id); fechar(); }}><span><b>{p.nome}</b></span></button>)}</div></div>)}
        </section>
      )}
      <section>
        <h4>Instrumento</h4>
        <div className="lista em-duas">
          {FRONTENDS.map((f) => (
            <button key={f.id} role="menuitem" title={f.sobre} className={f.id === atual ? 'ativo' : ''} onClick={() => trocar(f.id)}>
              <i>{ICONES[f.id]}</i><span><b>{f.nome}</b></span>
            </button>
          ))}
        </div>
      </section>
      <section>
        <h4>Som <small>no {F.nome.toLowerCase()}</small></h4>
        {FAMILIAS.map((fam) => {
          const os = INSTRUMENTOS.filter((i) => i.familia === fam && (!F.timbres || F.timbres.includes(i.id)));
          return os.length ? <div key={fam} className="familia"><h5>{fam}</h5><div className="chips">{os.map((i) => <button key={i.id} role="menuitem" className={i.id === som ? 'ativo' : ''} title={i.sobre} onClick={() => { trocarSom(i.id); fechar(); }}>{i.nome}</button>)}</div></div> : null;
        })}
      </section>
    </div>
  );
}
