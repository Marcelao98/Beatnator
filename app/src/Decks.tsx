// Os toca-discos: dois pratos com as faixas do Estúdio (os mp3 de saida/), um crossfader no meio e, em cada prato,
// andamento, filtro, volume e ponto de volta (cue). O andamento é de vinil: mais rápido fica mais agudo. Arrastar o
// prato leva a música pra frente e pra trás.
// É o básico de uma mesa de DJ: ainda não há sincronia automática de batida nem scratch com som de verdade (roadmap, E11).
// Teclado do computador: Q toca/pausa o prato A, P o prato B; ← → movem o crossfader.
import { useEffect, useRef, useState } from 'react';
import { useTeclas, type Frontend } from './instrumento';
import { motor } from './motor';

type Faixa = { id: string; titulo: string; prefixo: string; versoes: string[] };
const relogio = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function Prato({ lado, faixas, saida, tecla, registra }: { lado: 'A' | 'B'; faixas: Faixa[]; saida: GainNode | null; tecla: string; registra: (alterna: () => void) => void }) {
  const audio = useRef<HTMLAudioElement | null>(null), filtro = useRef<BiquadFilterNode | null>(null), volume = useRef<GainNode | null>(null);
  const [qual, setQual] = useState(''), [tocando, setTocando] = useState(false), [pos, setPos] = useState(0), [dur, setDur] = useState(0);
  const [andamento, setAndamento] = useState(0), [corte, setCorte] = useState(0), [vol, setVol] = useState(0.9), [cue, setCue] = useState(0);
  const arrasto = useRef<{ ang: number; tocava: boolean } | null>(null);

  useEffect(() => {
    if (!saida) return;
    const a = new Audio(); a.preload = 'auto'; (a as HTMLAudioElement & { preservesPitch: boolean }).preservesPitch = false; audio.current = a;
    const c = saida.context as AudioContext, fonte = c.createMediaElementSource(a), f = c.createBiquadFilter(), v = c.createGain(); f.type = 'allpass'; v.gain.value = 0.9;
    fonte.connect(f); f.connect(v); v.connect(saida); filtro.current = f; volume.current = v;
    const tempo = () => setPos(a.currentTime), meta = () => setDur(a.duration || 0), fim = () => setTocando(false);
    a.addEventListener('timeupdate', tempo); a.addEventListener('loadedmetadata', meta); a.addEventListener('ended', fim); a.addEventListener('pause', fim); a.addEventListener('play', () => setTocando(true));
    return () => { a.pause(); a.removeAttribute('src'); a.load(); v.disconnect(); };
  }, [saida]);
  const alterna = () => { const a = audio.current; if (!a || !a.src) return; motor.ligar(); if (a.paused) void a.play().catch(() => {}); else a.pause(); };
  registra(alterna);
  const escolhe = (id: string) => { const a = audio.current, f = faixas.find((x) => x.id === id); setQual(id); setCue(0); setPos(0); if (!a) return; a.pause(); if (f) { a.src = `/api/arquivo?c=${encodeURIComponent(`saida/${f.prefixo}-${f.versoes.at(-1)}.mp3`)}`; a.load(); } };
  useEffect(() => { if (audio.current) audio.current.playbackRate = 1 + andamento; }, [andamento]);
  useEffect(() => { volume.current?.gain.setTargetAtTime(vol, volume.current.context.currentTime, 0.02); }, [vol]);
  useEffect(() => {                                           // um botão só: pra esquerda corta os agudos, pra direita corta os graves, no meio não mexe
    const f = filtro.current; if (!f) return;
    if (Math.abs(corte) < 0.04) f.type = 'allpass'; else if (corte < 0) { f.type = 'lowpass'; f.frequency.value = 18000 * 2 ** (corte * 7); } else { f.type = 'highpass'; f.frequency.value = 30 * 2 ** (corte * 8); }
    f.Q.value = 1.2;
  }, [corte]);

  const angulo = (ev: React.PointerEvent<HTMLDivElement>) => { const r = ev.currentTarget.getBoundingClientRect(); return Math.atan2(ev.clientY - r.top - r.height / 2, ev.clientX - r.left - r.width / 2); };
  return (
    <div className={`prato-dj ${tocando ? 'girando' : ''}`}>
      <div className="disco-dj" style={{ '--volta': `${1.8 / (1 + andamento)}s`, '--giro': `${(pos / 1.8) * 360}deg` } as React.CSSProperties} title="Arrasta o disco pra levar a música pra frente e pra trás"
        onPointerDown={(ev) => { const a = audio.current; if (!a || !a.src) return; ev.preventDefault(); ev.currentTarget.setPointerCapture(ev.pointerId); arrasto.current = { ang: angulo(ev), tocava: !a.paused }; a.pause(); }}
        onPointerMove={(ev) => {
          const a = audio.current, d = arrasto.current; if (!a || !d) return;
          let dif = angulo(ev) - d.ang; if (dif > Math.PI) dif -= 2 * Math.PI; if (dif < -Math.PI) dif += 2 * Math.PI; d.ang = angulo(ev);
          a.currentTime = Math.max(0, Math.min(a.duration || 0, a.currentTime + (dif / (2 * Math.PI)) * 1.8)); setPos(a.currentTime);      // uma volta do disco = 1,8 s (33 rotações por minuto)
        }}
        onPointerUp={() => { const a = audio.current, d = arrasto.current; arrasto.current = null; if (a && d?.tocava) void a.play().catch(() => {}); }}
        onPointerCancel={() => { arrasto.current = null; }}>
        <b>{lado}</b>
      </div>
      <div className="painel-dj">
        <select value={qual} onChange={(x) => { escolhe(x.target.value); x.target.blur(); }}><option value="">escolhe uma faixa…</option>{faixas.map((f) => <option key={f.id} value={f.id}>{f.titulo}</option>)}</select>
        <div className="linha-dj"><button className="tocar" disabled={!qual} onClick={(x) => { alterna(); x.currentTarget.blur(); }}>{tocando ? '❚❚' : '▶'} <kbd>{tecla}</kbd></button>
          <button disabled={!qual} title="Volta pro ponto marcado" onClick={(x) => { if (audio.current) { audio.current.currentTime = cue; setPos(cue); } x.currentTarget.blur(); }}>⏮ volta</button>
          <button disabled={!qual} title="Marca aqui o ponto de volta (cue)" onClick={(x) => { setCue(pos); x.currentTarget.blur(); }}>marca {relogio(cue)}</button>
          <span>{relogio(pos)} / {relogio(dur)}</span></div>
        <label>andamento {andamento >= 0 ? '+' : ''}{Math.round(andamento * 100)}%<input type="range" min={-0.16} max={0.16} step={0.005} value={andamento} onChange={(x) => setAndamento(Number(x.target.value))} onDoubleClick={() => setAndamento(0)} /></label>
        <label>filtro {Math.abs(corte) < 0.04 ? 'aberto' : corte < 0 ? 'corta agudos' : 'corta graves'}<input type="range" min={-1} max={1} step={0.02} value={corte} onChange={(x) => setCorte(Number(x.target.value))} onDoubleClick={() => setCorte(0)} /></label>
        <label>volume<input type="range" min={0} max={1} step={0.01} value={vol} onChange={(x) => setVol(Number(x.target.value))} /></label>
      </div>
    </div>
  );
}

export function Decks() {
  const [faixas, setFaixas] = useState<Faixa[]>([]), [x, setX] = useState(0.5), [erro, setErro] = useState('');
  const [nos, setNos] = useState<{ a: GainNode; b: GainNode } | null>(null);
  const pratos = useRef<{ a: () => void; b: () => void }>({ a: () => {}, b: () => {} });
  useEffect(() => {
    void fetch('/api/faixas').then((r) => r.json()).then((l) => { if (Array.isArray(l)) setFaixas(l); }).catch(() => setErro('Não consegui ler as faixas do Estúdio.'));
    const saida = motor.entradaExterna(), c = saida.context, a = c.createGain(), b = c.createGain(); a.connect(saida); b.connect(saida); setNos({ a, b });
    return () => { a.disconnect(); b.disconnect(); };
  }, []);
  useEffect(() => { if (!nos) return; const t = nos.a.context.currentTime; nos.a.gain.setTargetAtTime(Math.cos((x * Math.PI) / 2), t, 0.015); nos.b.gain.setTargetAtTime(Math.sin((x * Math.PI) / 2), t, 0.015); }, [x, nos]);      // potência igual: no meio os dois soam, sem buraco de volume
  useTeclas((c) => {
    if (c === 'KeyQ') pratos.current.a(); else if (c === 'KeyP') pratos.current.b(); else if (c === 'ArrowLeft') setX((v) => Math.max(0, v - 0.1)); else if (c === 'ArrowRight') setX((v) => Math.min(1, v + 0.1)); else return false;
    return true;
  }, () => {});
  return (
    <div className="decks">
      <Prato lado="A" tecla="Q" faixas={faixas} saida={nos?.a ?? null} registra={(f) => { pratos.current.a = f; }} />
      <div className="crossfader"><small>A</small><input type="range" min={0} max={1} step={0.01} value={x} onChange={(v) => setX(Number(v.target.value))} onDoubleClick={() => setX(0.5)} title="Crossfader: de um prato pro outro (setas ← →)" /><small>B</small>
        <span>{erro || (faixas.length ? 'crossfader' : 'nenhuma faixa renderizada em saida/')}</span></div>
      <Prato lado="B" tecla="P" faixas={faixas} saida={nos?.b ?? null} registra={(f) => { pratos.current.b = f; }} />
    </div>
  );
}

export const decks: Frontend = {
  id: 'decks', nome: 'Toca-discos', sobre: 'dois pratos com as faixas do Estúdio', Tela: Decks, padrao: 'piano',
  geometria: () => null,
  dica: 'Escolhe uma faixa do Estúdio em cada prato e dá play (Q e P). O controle do meio passa de um prato pro outro (setas ← →). Em cada prato dá pra mexer no andamento, no filtro e no volume, marcar um ponto de volta e arrastar o disco pra frente e pra trás.',
};
