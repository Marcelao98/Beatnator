import { useEffect, useRef, useState } from 'react';
import { Aprender } from './Aprender';
import { Estudio } from './Estudio';
import { Lied } from './Lied';
import { Palco } from './Palco';
import { MenuDeAbas } from './MenuDeInstrumentos';
import { motor } from './motor';
import { BATIDAS, COMPASSOS, GRAUS, PECAS, PROGRESSOES, carregar, ideiaDeMelodia, projetoNovo, salvar, type Camada, type Kit, type Nota, type Peca, type Projeto } from './projeto';
import { NOMES, baseDoTom, nome, nomeDoAcorde, notaDoGrau, triade } from './teoria';

const CEL = 20;                                             // tamanho de uma célula do piano roll, em px
type Aba = 'palco' | 'aprender' | 'criar' | 'estudio';
const ABAS: { id: Aba; nome: string }[] = [{ id: 'palco', nome: 'Palco' }, { id: 'aprender', nome: 'Aprender' }, { id: 'criar', nome: 'Criar' }, { id: 'estudio', nome: 'Estúdio' }];
const KITS: { id: Kit; nome: string }[] = [{ id: 'trance', nome: 'Trance' }, { id: 'retro', nome: 'Retro 8 bits' }, { id: 'piano', nome: 'Piano' }];
const CAMADAS: { id: Camada; nome: string }[] = [{ id: 'melodia', nome: 'Melodia' }, { id: 'acordes', nome: 'Acordes' }, { id: 'baixo', nome: 'Baixo' }, { id: 'bateria', nome: 'Bateria' }];

export default function App() {
  const [proj, setProj] = useState<Projeto>(carregar);
  const atual = useRef(proj); atual.current = proj;
  const [exemplo] = useState(location.hash === '#ode');
  const [aba, setAba] = useState<Aba>(location.hash === '#aprender' ? 'aprender' : location.hash === '#criar' ? 'criar' : location.hash === '#estudio' ? 'estudio' : 'palco');
  useEffect(() => { history.replaceState(null, '', aba === 'palco' ? location.pathname : `#${aba}`); }, [aba]);
  const [tocando, setTocando] = useState(false);
  const [pos, setPos] = useState(-1);
  const [mexeu, setMexeu] = useState(false);
  useEffect(() => salvar(proj), [proj]);

  const muda = (parte: Partial<Projeto>) => { setProj((p) => ({ ...p, ...parte })); setMexeu(true); };
  const alterna = () => {
    if (motor.tocando) { motor.parar(); setTocando(false); setPos(-1); }
    else { motor.tocar(() => atual.current); setTocando(true); }
  };
  useEffect(() => {
    if (!tocando) return;
    let q = 0; const laco = () => { setPos(motor.posicao()); q = requestAnimationFrame(laco); };
    q = requestAnimationFrame(laco); return () => cancelAnimationFrame(q);
  }, [tocando]);
  useEffect(() => {
    const tecla = (e: KeyboardEvent) => {
      if (e.code === 'Space' && abaAtual.current === 'criar' && !(e.target instanceof HTMLInputElement) && !(e.target instanceof HTMLButtonElement)) { e.preventDefault(); alterna(); }
    };
    window.addEventListener('keydown', tecla); return () => window.removeEventListener('keydown', tecla);
  }, []);
  const [menu, setMenu] = useState<{ x: number; y: number } | null>(null);
  const irPara = ABAS.map((x) => ({ nome: x.nome, ativo: aba === x.id, feito: () => setAba(x.id) }));
  const abaAtual = useRef(aba); abaAtual.current = aba;
  useEffect(() => { if (aba !== 'criar' && motor.tocando) { motor.parar(); setTocando(false); setPos(-1); } if (aba === 'criar') void motor.carregarPiano(); }, [aba]);

  return (
    <div className={`app em-${aba}`} data-kit={aba === 'criar' ? proj.kit : 'piano'} onContextMenu={(x) => { if (aba === 'palco' || (x.target as Element).closest('input, textarea, a, [contenteditable]')) return; x.preventDefault(); setMenu({ x: x.clientX, y: x.clientY }); }}>
      {menu && aba !== 'palco' && <MenuDeAbas x={menu.x} y={menu.y} geral={{ acoes: [], abas: irPara }} fechar={() => setMenu(null)} />}
      <Pautas />
      <header>
        <h1>BEAT<span>NATOR</span></h1>
        <nav>{ABAS.map((x) => <button key={x.id} className={aba === x.id ? 'ativa' : ''} onClick={() => setAba(x.id)}>{x.nome}</button>)}</nav>
        {aba === 'criar' && (
          <div className="kits" title="O mundo de som: troca todos os instrumentos de uma vez">
            {KITS.map((k) => <button key={k.id} className={proj.kit === k.id ? 'ativa' : ''} onClick={() => muda({ kit: k.id })}>{k.nome}</button>)}
          </div>
        )}
        {aba === 'criar' && (
          <div className="transporte">
            <label title="O tom: em que nota a música 'mora'">Tom
              <select value={proj.tom} onChange={(e) => muda({ tom: Number(e.target.value) })}>{NOMES.map((n, i) => <option key={i} value={i}>{n}</option>)}</select>
              <span className="modo">{proj.modo}</span>
            </label>
            <label title="Batidas por minuto: a velocidade">{proj.bpm} bpm
              <input type="range" min={70} max={180} value={proj.bpm} onChange={(e) => muda({ bpm: Number(e.target.value) })} />
            </label>
            <button className="play" onClick={alterna} title="Espaço">{tocando ? '■ Parar' : '▶ Tocar'}</button>
          </div>
        )}
      </header>
      {aba === 'palco' ? <Palco exemplo={exemplo} abas={irPara} /> : aba === 'estudio' ? <Estudio /> : aba === 'aprender' ? <Aprender irCriar={() => setAba('criar')} /> : (
        <main>
          <Lied humor={tocando ? 'feliz' : 'calma'}>
            <p>{!tocando && !mexeu ? 'Bem-vindo ao meu palco, aprendiz. Aperta Tocar (ou a barra de espaço). Depois a gente mexe em tudo.'
              : !mexeu ? 'Isso já é música. Agora estraga do seu jeito: clica numa nota pra apagar, num quadrado vazio pra criar, e troca o clima ali embaixo.'
              : 'As faixas mais claras em cada compasso são as notas do acorde. Nos tempos fortes, elas sempre soam bem. O resto é caminho entre elas.'}</p>
          </Lied>
          <section>
            <div className="titulo"><h2>Clima</h2><small>os acordes: o chão da música, um por compasso</small></div>
            <div className="chips">
              {PROGRESSOES.map((pg) => (
                <button key={pg.nome} title={pg.clima} className={pg.graus.join() === proj.acordes.join() && pg.modo === proj.modo ? 'ativa' : ''}
                  onClick={() => muda({ acordes: [...pg.graus], modo: pg.modo })}>{pg.nome}<small>{pg.clima}</small></button>
              ))}
            </div>
            <Acordes proj={proj} muda={muda} pos={pos} />
          </section>
          <section>
            <div className="titulo"><h2>Melodia</h2><small>clica pra criar, arrasta pra esticar, clica na nota pra apagar</small>
              <span className="acoes">
                <button onClick={() => muda({ melodia: ideiaDeMelodia(proj.acordes) })}>🎲 Ideia nova</button>
                <button onClick={() => muda({ melodia: [] })}>Limpar</button>
              </span>
            </div>
            <Rolo proj={proj} muda={muda} pos={pos} />
          </section>
          <section>
            <div className="titulo"><h2>Batida</h2><small>um compasso de 16 passos, que se repete</small>
              <span className="acoes">{BATIDAS.map((b) => <button key={b.nome} onClick={() => muda({ bateria: structuredClone(b.bateria) })}>{b.nome}</button>)}</span>
            </div>
            <Grade proj={proj} muda={muda} pos={pos} />
          </section>
          <section>
            <div className="titulo"><h2>Camadas</h2><small>desliga uma pra ouvir o resto</small>
              <span className="acoes"><button onClick={() => { if (confirm('Começar uma música nova? A atual será apagada.')) { setProj(projetoNovo(proj.kit)); setMexeu(false); } }}>Música nova</button></span>
            </div>
            <div className="chips">
              {CAMADAS.map((c) => <button key={c.id} className={proj.mudo[c.id] ? '' : 'ativa'} onClick={() => muda({ mudo: { ...proj.mudo, [c.id]: !proj.mudo[c.id] } })}>{proj.mudo[c.id] ? '○' : '●'} {c.nome}</button>)}
            </div>
          </section>
        </main>
      )}
    </div>
  );
}

type P = { proj: Projeto; muda: (p: Partial<Projeto>) => void; pos: number };

function Acordes({ proj, muda, pos }: P) {
  const [aberto, setAberto] = useState<number | null>(null);
  const compasso = pos < 0 ? -1 : Math.floor(pos / 16);
  const ouvir = (grau: number) => motor.toque(triade(proj.tom, proj.modo, grau, 60), proj.kit, 0.7);
  return (
    <div className="acordes">
      <div className="fila">
        {proj.acordes.map((g, c) => (
          <button key={c} className={`${c === compasso ? 'agora' : ''} ${c === aberto ? 'aberto' : ''}`} onClick={() => { setAberto(aberto === c ? null : c); ouvir(g); }}>
            <small>{c + 1}</small>{nomeDoAcorde(proj.tom, proj.modo, g)}
          </button>
        ))}
      </div>
      {aberto !== null && (
        <div className="opcoes">
          <span>Compasso {aberto + 1}:</span>
          {[0, 1, 2, 3, 4, 5, 6].map((g) => (
            <button key={g} className={proj.acordes[aberto] === g ? 'ativa' : ''}
              onClick={() => { ouvir(g); muda({ acordes: proj.acordes.map((x, i) => (i === aberto ? g : x)) }); }}>{nomeDoAcorde(proj.tom, proj.modo, g)}</button>
          ))}
        </div>
      )}
    </div>
  );
}

function Rolo({ proj, muda, pos }: P) {
  const arrasto = useRef<Nota | null>(null);
  const base = baseDoTom(proj.tom), cols = COMPASSOS * 8;
  const midi = (g: number) => notaDoGrau(proj.tom, proj.modo, g, base);
  const onde = (e: React.MouseEvent<HTMLDivElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    return { p: Math.max(0, Math.min(cols - 1, Math.floor((e.clientX - r.left) / CEL))), g: GRAUS - 1 - Math.max(0, Math.min(GRAUS - 1, Math.floor((e.clientY - r.top) / CEL))) };
  };
  const desce = (e: React.MouseEvent<HTMLDivElement>) => {
    const { p, g } = onde(e); const nova = { p, d: 1, g };
    arrasto.current = nova; motor.toque([midi(g)], proj.kit, 0.25);
    muda({ melodia: [...proj.melodia.filter((n) => !(n.p <= p && p < n.p + n.d)), nova] });   // uma nota por vez: melodia é uma voz só
  };
  const move = (e: React.MouseEvent<HTMLDivElement>) => {
    const n = arrasto.current; if (!n) return;
    const d = Math.max(1, onde(e).p - n.p + 1); if (d === n.d) return;
    const maior = { ...n, d }; arrasto.current = maior;
    muda({ melodia: [...proj.melodia.filter((x) => x !== n && !(x.p > n.p && x.p < n.p + d)), maior] });
  };
  const solta = () => { arrasto.current = null; };
  return (
    <div className="rolo">
      <div className="nomes">{Array.from({ length: GRAUS }, (_, i) => GRAUS - 1 - i).map((g) => <span key={g} className={g % 7 === 0 ? 'tonica' : ''} onClick={() => motor.toque([midi(g)], proj.kit)}>{nome(midi(g))}</span>)}</div>
      <div className="rolagem">
        <div className="tela" style={{ width: cols * CEL, height: GRAUS * CEL }} onMouseDown={desce} onMouseMove={move} onMouseUp={solta} onMouseLeave={solta}>
          {proj.acordes.flatMap((grau, c) => Array.from({ length: GRAUS }, (_, g) => g).filter((g) => [0, 2, 4].includes((((g - grau) % 7) + 7) % 7)).map((g) => (
            <i key={`${c}-${g}`} className="doacorde" style={{ left: c * 8 * CEL, top: (GRAUS - 1 - g) * CEL, width: 8 * CEL, height: CEL }} />
          )))}
          {proj.melodia.map((n, i) => (
            <b key={i} className={pos >= 0 && n.p * 2 <= pos && pos < (n.p + n.d) * 2 ? 'soando' : ''} style={{ left: n.p * CEL, top: (GRAUS - 1 - n.g) * CEL, width: n.d * CEL - 2, height: CEL - 2 }}
              onMouseDown={(e) => { e.stopPropagation(); muda({ melodia: proj.melodia.filter((x) => x !== n) }); }} />
          ))}
          {pos >= 0 && <u style={{ left: (pos / 2) * CEL }} />}
        </div>
      </div>
    </div>
  );
}

function Grade({ proj, muda, pos }: P) {
  const s = pos < 0 ? -1 : pos % 16;
  const troca = (peca: Peca, i: number) => {
    const linha = proj.bateria[peca].map((v, j) => (j === i ? !v : v));
    if (linha[i]) motor.bateria(peca, proj.kit);
    muda({ bateria: { ...proj.bateria, [peca]: linha } });
  };
  return (
    <div className="grade">
      {PECAS.map(({ id, nome: rotulo }) => (
        <div key={id} className="linha">
          <span onClick={() => motor.bateria(id, proj.kit)}>{rotulo}</span>
          {proj.bateria[id].map((v, i) => <button key={i} className={`${v ? 'on' : ''} ${i % 4 === 0 ? 'tempo' : ''} ${i === s ? 'agora' : ''}`} onClick={() => troca(id, i)} aria-label={`${rotulo}, passo ${i + 1}`} />)}
        </div>
      ))}
    </div>
  );
}

/** o fundo: pautas de luz atravessando o palco, como na arte da Lied */
function Pautas() {
  const onda = (y: number) => `M -50 ${y} C 300 ${y - 90}, 600 ${y + 110}, 900 ${y} S 1500 ${y - 100}, 1850 ${y + 30}`;
  return (
    <svg className="pautas" viewBox="0 0 1800 900" preserveAspectRatio="xMidYMid slice" aria-hidden>
      {[150, 560].map((base, k) => (
        <g key={k} className={`pauta p${k}`}>
          {[0, 1, 2, 3, 4].map((i) => <path key={i} d={onda(base + i * 16)} />)}
          {[['♪', 260], ['♫', 640], ['♩', 1010], ['♬', 1420]].map(([n, x], i) => <text key={i} x={x} y={base + 34 + (i % 2 ? -46 : 30)}>{n}</text>)}
        </g>
      ))}
    </svg>
  );
}
