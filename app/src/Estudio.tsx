// O Estúdio: as faixas do repositório (ouvir, comparar versões, pular pelos capítulos) e, ao lado, a IA trabalhando
// na pasta do Beatnator pela ponte do Benjamim — o mesmo que se faz pelo terminal, com tela.
import '@benjamim/ui/styles.css';
import { ChatPanel } from '@benjamim/ui';
import { useEffect, useRef, useState } from 'react';

type Faixa = { id: string; titulo: string; autor: string; prefixo: string; versoes: string[]; capitulos: { t: number; nome: string }[]; arte: string | null };
type Partitura = { id: string; titulo: string; autor: string; bpm: number; trilhas: { nome: string; notas: number }[]; batidas: number };
type Ambiente = { raiz: string; ia: { url: string; token: string; agentes: string[] } | null };
const arq = (c: string) => `/api/arquivo?c=${encodeURIComponent(c)}`;
/** põe um texto na caixa da conversa, pronto pra pessoa completar e enviar; se não achar a caixa, copia */
function levarPraConversa(texto: string): boolean {
  const caixa = document.querySelector<HTMLTextAreaElement>('.conversa textarea');
  if (!caixa) { void navigator.clipboard.writeText(texto); return false; }
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')!.set!.call(caixa, texto);
  caixa.dispatchEvent(new Event('input', { bubbles: true })); caixa.focus(); caixa.setSelectionRange(texto.length, texto.length);
  return true;
}
const ESTILOS = ['Trance', 'Retro 8 bits', 'Rave', 'Orquestra', 'Percussão de pedrada', 'Surpresa da Lied'];
const PARTIDAS = [['zero', 'Do zero'], ['musica', 'De uma música que existe'], ['partitura', 'De uma partitura'], ['letra', 'De uma letra minha']] as const;
const relogio = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

export function Estudio() {
  const [faixas, setFaixas] = useState<Faixa[] | null>(null);
  const [amb, setAmb] = useState<Ambiente | null>(null);
  const [id, setId] = useState<string | null>(null);
  const [partituras, setPartituras] = useState<Partitura[]>([]), [part, setPart] = useState<Partitura | null>(null);
  const [versao, setVersao] = useState<string | null>(null);
  const [t, setT] = useState(0), [dur, setDur] = useState(0), [tocando, setTocando] = useState(false), [copiado, setCopiado] = useState(false);
  const [nova, setNova] = useState(false), [ideia, setIdeia] = useState(''), [estilos, setEstilos] = useState<string[]>([]), [partida, setPartida] = useState<string>('zero'), [fonte, setFonte] = useState('');
  const audio = useRef<HTMLAudioElement>(null), retomar = useRef<{ t: number; tocar: boolean } | null>(null);

  const recarregar = () => { fetch('/api/partituras').then((r) => r.json()).then((l: (Partitura & { estudio: boolean })[]) => setPartituras(Array.isArray(l) ? l.filter((x) => x.estudio) : [])).catch(() => setPartituras([])); return buscaFaixas(); };
  const buscaFaixas = () => fetch('/api/faixas').then((r) => r.json()).then((f: Faixa[]) => { setFaixas(f); setId((a) => a ?? f[0]?.id ?? null); }).catch(() => setFaixas([]));
  useEffect(() => { void recarregar(); fetch('/api/ambiente').then((r) => r.json()).then(setAmb).catch(() => setAmb(null)); }, []);
  const faixa = faixas?.find((f) => f.id === id) ?? null;
  useEffect(() => { setVersao(faixa?.versoes.at(-1) ?? null); setT(0); retomar.current = null; }, [id]);
  const v = versao && faixa?.versoes.includes(versao) ? versao : faixa?.versoes.at(-1) ?? null;

  const trocarVersao = (nova: string) => { const a = audio.current; if (a) retomar.current = { t: a.currentTime, tocar: !a.paused }; setVersao(nova); };   // A/B no mesmo ponto
  const ir = (s: number) => { const a = audio.current; if (a) { a.currentTime = s; void a.play(); } };
  const cap = faixa?.capitulos.filter((c) => c.t <= t).at(-1);
  const copiar = () => {
    if (!faixa || !v) return;
    const colou = levarPraConversa(`Na faixa "${faixa.titulo}" (musicas/${faixa.id}, ${v}), em ${relogio(t)}${cap ? ` ("${cap.nome}")` : ''}: `);
    if (!colou) { setCopiado(true); window.setTimeout(() => setCopiado(false), 1600); }
  };

  const pedir = () => {
    const rotulo = PARTIDAS.find(([k]) => k === partida)?.[1] ?? '';
    levarPraConversa([`Lied, quero criar uma música nova.`, `A ideia: ${ideia.trim()}`, estilos.length ? `Estilo: ${estilos.join(' + ')}.` : '',
      `Ponto de partida: ${rotulo.toLowerCase()}${fonte.trim() ? ` (${fonte.trim()})` : ''}.`, `Antes de escrever qualquer código, me conta a estrutura que você imagina, com os tempos.`].filter(Boolean).join('\n'));
    setNova(false);
  };

  return (
    <div className="estudio">
      <aside className="prateleira">
        <h2>Faixas <button onClick={() => void recarregar()} title="Procurar versões novas">↻</button></h2>
        <button className="tocar novamusica" onClick={() => { audio.current?.pause(); setPart(null); setNova(true); }}>＋ Música nova</button>
        {faixas === null ? <p className="vazio">Procurando…</p> : !faixas.length ? <p className="vazio">Nenhuma faixa com áudio em saida/ ainda.</p> : faixas.map((f) => (
          <button key={f.id} className={`disco ${f.id === id && !nova && !part ? 'ativa' : ''}`} onClick={() => { setId(f.id); setNova(false); setPart(null); }}>
            {f.arte ? <img src={arq(f.arte)} alt="" /> : <span className="semarte">♪</span>}
            <span><b>{f.titulo}</b><small>{f.versoes.length} {f.versoes.length === 1 ? 'versão' : 'versões'}</small></span>
          </button>
        ))}
        {partituras.length > 0 && <h2 className="sub">Partituras</h2>}
        {partituras.map((x) => (
          <button key={x.id} className={`disco ${part?.id === x.id ? 'ativa' : ''}`} onClick={() => { audio.current?.pause(); setNova(false); setPart(x); }}>
            <span className="semarte">𝄞</span><span><b>{x.titulo}</b><small>{x.trilhas.length} {x.trilhas.length === 1 ? 'trilha' : 'trilhas'}</small></span>
          </button>
        ))}
      </aside>
      <section className="mesa">
        {nova ? (
          <div className="novaform">
            <h2>Música nova</h2>
            <p className="vazio">Conta a ideia do jeito que vier. A Lied devolve a estrutura antes de fazer, você ajusta, e a primeira versão aparece na prateleira.</p>
            <label>O que você imagina?
              <textarea value={ideia} onChange={(x) => setIdeia(x.target.value)} rows={5} autoFocus placeholder="Ex.: um trance épico que começa com um coração batendo e alguém sussurrando, e explode num hino…" />
            </label>
            <div><span>Estilo (pode misturar)</span>
              <div className="chips">{ESTILOS.map((x) => <button key={x} className={estilos.includes(x) ? 'ativa' : ''} onClick={() => setEstilos(estilos.includes(x) ? estilos.filter((y) => y !== x) : [...estilos, x])}>{x}</button>)}</div>
            </div>
            <div><span>Ponto de partida</span>
              <div className="chips">{PARTIDAS.map(([k, r]) => <button key={k} className={partida === k ? 'ativa' : ''} onClick={() => setPartida(k)}>{r}</button>)}</div>
            </div>
            {partida !== 'zero' && (
              <label>{partida === 'musica' ? 'Qual música? (nome ou link)' : partida === 'partitura' ? 'Onde está a partitura? (arquivo ou link)' : 'A letra'}
                {partida === 'letra' ? <textarea value={fonte} onChange={(x) => setFonte(x.target.value)} rows={4} /> : <input value={fonte} onChange={(x) => setFonte(x.target.value)} />}
              </label>
            )}
            <div className="pares"><button className="tocar" disabled={!ideia.trim() || !amb?.ia} onClick={pedir}>Levar pra Lied →</button><button onClick={() => setNova(false)}>Cancelar</button></div>
            {!amb?.ia && <p className="vazio">A conversa está desligada: abra o app com <kbd>bash app/rodar.sh</kbd>.</p>}
          </div>
        ) : part ? (
          <div className="novaform">
            <h2>{part.titulo}</h2>
            <p className="vazio">{part.autor ? `${part.autor} · ` : ''}{part.bpm} bpm · {relogio((part.batidas / part.bpm) * 60)} · na estante como <kbd>{part.id}</kbd></p>
            <ul className="capitulos">{part.trilhas.map((t, i) => <li key={i}><span>{t.notas}</span>notas · {t.nome}</li>)}</ul>
            <div className="pares">
              <button className="tocar" onClick={() => { location.hash = `#p=${part.id}`; location.reload(); }}>▶ Tocar no Palco</button>
              <button disabled={!amb?.ia} onClick={() => levarPraConversa(`Lied, quero uma faixa a partir da partitura "${part.titulo}" (id ${part.id} em app/dados/estante.db).\nA ideia: `)}>Pedir um arranjo pra Lied →</button>
            </div>
          </div>
        ) : !faixa || !v ? <p className="vazio">Escolhe uma faixa na prateleira.</p> : (
          <>
            <div className="capa" style={faixa.arte ? { backgroundImage: `linear-gradient(#070a1700 30%, #070a17 96%), url("${arq(faixa.arte)}")` } : undefined}>
              <div><h2>{faixa.titulo}</h2><small>{faixa.autor}</small></div>
            </div>
            <div className="controles">
              <button className="tocar" onClick={() => { const a = audio.current; if (a) void (a.paused ? a.play() : a.pause()); }}>{tocando ? '❚❚' : '▶'}</button>
              <span className="tempo">{relogio(t)} <small>/ {relogio(dur)}</small></span>
              <div className="pares">{faixa.versoes.map((x) => <button key={x} className={x === v ? 'ativa' : ''} onClick={() => trocarVersao(x)} title="Troca de versão no mesmo ponto da música">{x}</button>)}</div>
              <span className="espaco" />
              <button onClick={copiar} title="Copia a faixa, a versão e o minuto pra colar na conversa">{copiado ? 'Copiado ✓' : `Comentar ${relogio(t)}`}</button>
            </div>
            <div className="linha" onClick={(e) => { const r = e.currentTarget.getBoundingClientRect(); if (dur) ir(((e.clientX - r.left) / r.width) * dur); }}>
              {dur > 0 && faixa.capitulos.map((c, i) => {
                const fim = faixa.capitulos[i + 1]?.t ?? dur;
                return <i key={i} className={c === cap ? 'agora' : ''} style={{ left: `${(c.t / dur) * 100}%`, width: `${((fim - c.t) / dur) * 100}%` }} title={`${relogio(c.t)} ${c.nome}`} />;
              })}
              {dur > 0 && <u style={{ left: `${(t / dur) * 100}%` }} />}
            </div>
            <ol className="capitulos">
              {faixa.capitulos.length ? faixa.capitulos.map((c, i) => <li key={i} className={c === cap ? 'agora' : ''} onClick={() => ir(c.t)}><span>{relogio(c.t)}</span>{c.nome}</li>)
                : <li className="vazio">Essa faixa ainda não tem capítulos (eles vêm da descrição do vídeo).</li>}
            </ol>
            <audio ref={audio} src={arq(`saida/${faixa.prefixo}-${v}.mp3`)} preload="metadata"
              onLoadedMetadata={(e) => { const a = e.currentTarget; setDur(a.duration); const r = retomar.current; retomar.current = null; if (r) { a.currentTime = Math.min(r.t, a.duration - 0.5); if (r.tocar) void a.play(); } }}
              onTimeUpdate={(e) => setT(e.currentTarget.currentTime)} onPlay={() => setTocando(true)} onPause={() => setTocando(false)} />
          </>
        )}
      </section>
      <aside className="conversa">
        <h2>Lied</h2>
        {amb?.ia ? <ChatPanel serverUrl={amb.ia.url} token={amb.ia.token} defaultAgentId={amb.ia.agentes[0]} cwd={amb.raiz} />
          : <div className="vazio"><p>A IA está desligada.</p><p>Feche este servidor e abra o app com <kbd>bash app/rodar.sh</kbd>: ele liga a ponte com o Claude Code ou o Codex que estiverem instalados, trabalhando na pasta do Beatnator.</p></div>}
      </aside>
    </div>
  );
}
