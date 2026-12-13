// O Palco: a Lied, o piano, e as notas caindo em direção às teclas (o desenho segue o piano de notas do KOFstation:
// retângulos coloridos por trilha, que acendem ao chegar na linha, só que na vertical, estilo Guitar Hero).
import { useEffect, useRef, useState } from 'react';
import { FRONTEND_G, frontend } from './frontends';
import { Gravador } from './Gravador';
import { MenuRapido, Trilho, type Acao } from './MenuDeInstrumentos';
import type { FrontendId, Geometria } from './instrumento';
import { FAMILIAS, INSTRUMENTOS, motor, type InstId } from './motor';
import { CORES, abrirArquivo, type Musica } from './musica';
import { PRETA, acordeQueSoa, nome } from './teoria';

type Modo = 'ouvir' | 'tocar';
type Rastro = { midi: number; ini: number; fim: number | null };
const BATIDAS_NA_TELA = 6, JANELA = 0.45;       // quanto da música aparece; folga (em batidas) pra uma nota contar como certa

// a pauta dupla (clave de sol em cima, de fá embaixo): cada nota tem um degrau (linha ou espaço); o Dó central é o degrau 28
const DEGRAU = [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6];
const degrau = (midi: number) => (Math.floor(midi / 12) - 1) * 7 + DEGRAU[midi % 12];
const LINHAS = [18, 20, 22, 24, 26, 30, 32, 34, 36, 38];

type NaEstante = { id: string; titulo: string; autor: string; nivel: string; origem: string; licenca: string; fonte: string; estudio: boolean };

function faixaDaMusica(m: Musica | null): [number, number] {
  if (!m) return [36, 96];
  const todas = m.trilhas.flatMap((t) => t.notas.map((n) => n.midi));
  let lo = Math.floor((Math.min(...todas) - 1) / 12) * 12, hi = Math.ceil((Math.max(...todas) + 1) / 12) * 12;
  while (hi - lo < 36) { if (lo > 36) lo -= 12; if (hi - lo < 36 && hi < 96) hi += 12; if (lo <= 36 && hi >= 96) break; }
  return [Math.max(24, lo), Math.min(108, hi)];
}

export function Palco({ exemplo, abas }: { exemplo?: boolean; abas?: Acao[] }) {
  const [inst, setInst] = useState<InstId>(() => frontend(FRONTEND_G.ler()).padrao);
  const [musica, setMusica] = useState<Musica | null>(null);
  const [modo, setModo] = useState<Modo>('ouvir');
  const [minha, setMinha] = useState(0);
  const [tocando, setTocando] = useState(false);
  const [ritmo, setRitmo] = useState(1);
  const [acesas, setAcesas] = useState<Map<number, string>>(new Map());
  const [soando, setSoando] = useState<number[]>([]);
  const [placar, setPlacar] = useState({ certas: 0, total: 0, esperando: false, fim: false });
  const [pronto, setPronto] = useState(motor.pianoPronto);
  const [erro, setErro] = useState<string | null>(null);
  const [naEstante, setNaEstante] = useState('');
  const [espera, setEspera] = useState(true);                 // tocar junto: a música espera a pessoa, ou segue direto e conta os erros
  const [jogo, setJogo] = useState({ combo: 0, melhor: 0, perdidas: 0 });
  const [estante, setEstante] = useState<NaEstante[]>([]);
  const [salvo, setSalvo] = useState<string | null>(null);
  const [menu, setMenu] = useState<{ x: number; y: number } | null>(null);
  const tela = useRef<HTMLCanvasElement>(null);
  const arquivo = useRef<HTMLInputElement>(null);
  const F = frontend(FRONTEND_G.usar());
  const [lo, hi] = ((f: [number, number]) => F.faixa?.(f[0], f[1]) ?? f)(faixaDaMusica(musica));
  const geo = F.geometria(lo, hi, inst);

  // o que o laço de desenho precisa ler sem recriar o laço
  const e = useRef({ musica, modo, minha, tocando, ritmo, inst, lo, hi, espera, geo: geo as Geometria | null, pos: -2, ptr: [] as number[], certas: new Set<string>(), combo: 0, melhor: 0, perdidas: 0, pass: [] as number[], rastros: [] as Rastro[], apertadas: new Set<number>(), chaveAcesas: '', esperando: false });
  Object.assign(e.current, { musica, modo, minha, tocando, ritmo, inst, lo, hi, espera, geo });

  useEffect(() => { void motor.carregarPiano().then(() => setPronto(true)).catch(() => setErro('Não consegui carregar o som do piano.')); }, []);

  const carregar = (m: Musica) => {
    setMusica(m); setMinha(0); setErro(null); setSalvo(null); setJogo({ combo: 0, melhor: 0, perdidas: 0 }); setTocando(false); setAcesas(new Map());
    Object.assign(e.current, { pos: -2, ptr: m.trilhas.map(() => 0), certas: new Set<string>(), combo: 0, melhor: 0, perdidas: 0, pass: [] as number[], esperando: false });
    setPlacar({ certas: 0, total: m.trilhas[0].notas.length, esperando: false, fim: false });
  };
  const daEstante = async (id: string) => {
    try { const r = await fetch(`/api/partitura?id=${encodeURIComponent(id)}`); if (!r.ok) throw new Error('Não achei essa partitura na estante.'); carregar(await r.json()); setNaEstante(id); }
    catch (x) { setErro(String((x as Error).message)); }
  };
  useEffect(() => {
    void fetch('/api/partituras').then((r) => r.json()).then((l) => { if (Array.isArray(l)) setEstante(l); else setErro('A estante está vazia: rode pnpm estante na pasta app.'); }).catch(() => setErro('Não consegui abrir a estante de partituras.'));
    const guardada = /^#p=([\w-]+)$/.exec(location.hash)?.[1];
    if (guardada) void daEstante(guardada); else if (exemplo) void daEstante('ode-a-alegria');
  }, []);
  const salvar = async () => {
    if (!musica) return;
    try { const r = await fetch('/api/partituras', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(naEstante ? { id: naEstante } : { musica }) }); if (!r.ok) throw new Error((await r.json()).erro); setSalvo((await r.json()).id); }
    catch (x) { setErro(`Não consegui guardar no Estúdio: ${(x as Error).message}`); }
  };
  const totalDe = (m: Musica, qual: number) => (qual < 0 ? m.trilhas.reduce((n, t) => n + t.notas.length, 0) : m.trilhas[qual]?.notas.length ?? 0);
  const recomecar = () => { const m = e.current.musica; if (!m) return; setJogo({ combo: 0, melhor: 0, perdidas: 0 }); Object.assign(e.current, { pos: -2, ptr: m.trilhas.map(() => 0), certas: new Set<string>(), combo: 0, melhor: 0, perdidas: 0, pass: [] as number[], esperando: false }); setPlacar({ certas: 0, total: totalDe(m, e.current.minha), esperando: false, fim: false }); };
  /** troca a cara de tocar: o som vai pro que combina com ela, e o que estava apertado deixa de valer */
  const trocaFrontend = (id: FrontendId) => {
    const novo = frontend(id); FRONTEND_G.por(id); setInst(novo.padrao); e.current.apertadas.clear(); e.current.rastros = []; setSoando([]);
    if (!novo.geometria(lo, hi, novo.padrao) && modo === 'tocar') { setModo('ouvir'); recomecar(); }
  };
  const alterna = () => { motor.ligar(); if (!tocando && placar.fim) recomecar(); setTocando(!tocando); };
  const livre = () => { setNaEstante(''); setMusica(null); setTocando(false); setAcesas(new Map()); };

  const aoNota = (midi: number, apertou: boolean) => {
    const s = e.current, agora = performance.now();
    if (apertou) { s.apertadas.add(midi); s.rastros.push({ midi, ini: agora, fim: null }); }
    else { s.apertadas.delete(midi); for (const r of s.rastros) if (r.midi === midi && r.fim === null) r.fim = agora; }
    setSoando([...s.apertadas].sort((a, b) => a - b));
    if (!apertou || !s.musica || !s.geo || s.modo !== 'tocar' || !s.tocando) return;
    const dobra = s.geo.dobra;
    let acertou = false;
    for (const [ti, tr] of s.musica.trilhas.entries()) {
      if (s.minha >= 0 && ti !== s.minha) continue;
      const i = tr.notas.findIndex((n, k) => !s.certas.has(`${ti}:${k}`) && dobra(n.midi) === midi && Math.abs(n.t - s.pos) <= JANELA);
      if (i >= 0) { s.certas.add(`${ti}:${i}`); setPlacar((p) => ({ ...p, certas: s.certas.size })); acertou = true; break; }
    }
    if (acertou) { s.combo++; s.melhor = Math.max(s.melhor, s.combo); } else if (!s.espera) s.combo = 0;      // tecla errada só quebra a sequência no modo direto
    setJogo({ combo: s.combo, melhor: s.melhor, perdidas: s.perdidas });
  };

  // ------------------------------------------------------------ o laço: relógio, agendamento e desenho
  useEffect(() => {
    let quadro = 0, antes = performance.now();
    const laco = (agora: number) => {
      quadro = requestAnimationFrame(laco);
      const s = e.current, dt = Math.min(0.1, (agora - antes) / 1000); antes = agora;
      const m = s.musica;
      if (m && s.tocando) {
        const bps = (m.bpm / 60) * s.ritmo; let novo = s.pos + dt * bps, esperando = false;
        if (s.modo === 'tocar' && !s.espera) {              // modo direto: a música não espera; nota que passou sem ser tocada conta como perdida
          let perdeu = 0;
          m.trilhas.forEach((tr, ti) => {
            if (s.minha >= 0 && ti !== s.minha) return; s.pass[ti] ??= 0;
            while (s.pass[ti] < tr.notas.length && tr.notas[s.pass[ti]].t + JANELA < novo) { if (!s.certas.has(`${ti}:${s.pass[ti]}`)) perdeu++; s.pass[ti]++; }
          });
          if (perdeu) { s.perdidas += perdeu; s.combo = 0; setJogo({ combo: 0, melhor: s.melhor, perdidas: s.perdidas }); }
        }
        if (s.modo === 'tocar' && s.espera) {               // "tocar junto": a música espera a pessoa acertar a nota que chegou na linha
          m.trilhas.forEach((tr, ti) => {
            if (s.minha >= 0 && ti !== s.minha) return;
            for (let k = 0; k < tr.notas.length && tr.notas[k].t <= novo; k++) if (!s.certas.has(`${ti}:${k}`)) { novo = Math.max(s.pos, Math.min(novo, tr.notas[k].t)); esperando = true; break; }
          });
        }
        if (s.modo === 'ouvir') {                           // em "tocar junto" nada soa sozinho: só o que a pessoa tocar
          const ate = novo + 0.1 * bps, ctx = motor.agora();
          m.trilhas.forEach((tr, ti) => {
            while (s.ptr[ti] < tr.notas.length && tr.notas[s.ptr[ti]].t < ate) {
              const n = tr.notas[s.ptr[ti]++]; if (n.t >= s.pos - 0.05) motor.notaDe(tr.instrumento !== 'piano' ? tr.instrumento : s.inst === 'bateria' || s.inst === 'amostra' && !motor.temAmostra ? 'piano' : s.inst, n.midi, ctx + Math.max(0, (n.t - novo) / bps), n.d / bps, ti === 0 ? 0.85 : 0.6);
            }
          });
        }
        s.pos = novo;
        if (esperando !== s.esperando) { s.esperando = esperando; setPlacar((p) => ({ ...p, esperando })); }
        if (novo > m.fim + 1.5) { setTocando(false); setPlacar((p) => ({ ...p, fim: true, esperando: false })); }
        const novas = new Map<number, string>();
        m.trilhas.forEach((tr, ti) => { if (s.modo === 'tocar' && s.minha >= 0 && ti !== s.minha) return; for (const n of tr.notas) { if (n.t > s.pos) break; if (s.pos < n.t + n.d) novas.set(s.geo ? s.geo.dobra(n.midi) : n.midi, CORES[ti % CORES.length]); } });
        const chave = [...novas].join(); if (chave !== s.chaveAcesas) { s.chaveAcesas = chave; setAcesas(novas); }
      }
      desenhar(agora);
    };
    const desenhar = (agora: number) => {
      const cv = tela.current; if (!cv) return;
      const s = e.current, dpr = window.devicePixelRatio || 1, W = Math.round(cv.clientWidth * dpr), H = Math.round(cv.clientHeight * dpr);
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      const g = cv.getContext('2d')!; g.clearRect(0, 0, W, H);
      const geo = s.geo, X = (m: number) => { const r = geo?.raia(geo.dobra(m)); return r ? [r[0] * W, (r[1] - r[0]) * W] : [-1e5, 0]; };      // a raia da nota, já dobrada pro que o instrumento tem
      const Hp = s.musica ? Math.round(Math.min(168, cv.clientHeight * 0.36) * dpr) : 0, Hq = H - Hp;      // em cima a pauta, embaixo a queda
      g.save(); g.beginPath(); g.rect(0, Hp, W, Hq); g.clip();
      for (const k of geo?.notas ?? []) {                    // as raias: as escuras (teclas pretas) e as marcadas (um risco em cada Dó)
        const [x, w] = X(k);
        if (geo!.escura?.(k)) { g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(x, Hp, w, Hq); }
        if (geo!.marca?.(k)) { g.fillStyle = 'rgba(190,210,255,0.13)'; g.fillRect(x, Hp, Math.max(1, dpr), Hq); }
      }
      const m = s.musica;
      if (m && geo) {
        const ppb = Hq / BATIDAS_NA_TELA; g.textAlign = 'center'; g.textBaseline = 'bottom';
        const comp = m.compasso ?? 4, ana = m.anacruse ?? 0;
        for (let b = Math.ceil(s.pos); b < s.pos + BATIDAS_NA_TELA; b++) { g.fillStyle = Math.abs((b - ana) / comp - Math.round((b - ana) / comp)) < 1e-6 ? 'rgba(190,210,255,0.16)' : 'rgba(190,210,255,0.06)'; g.fillRect(0, H - (b - s.pos) * ppb, W, Math.max(1, dpr)); }
        m.trilhas.forEach((tr, ti) => {
          const cor = CORES[ti % CORES.length], eMinha = s.modo === 'tocar' && (s.minha < 0 || ti === s.minha);
          tr.notas.forEach((n, k) => {
            const y1 = H - (n.t - s.pos) * ppb, y0 = y1 - n.d * ppb; if (y0 > H || y1 < Hp) return;
            const [x, w] = X(n.midi), viva = n.t <= s.pos && s.pos < n.t + n.d, certa = eMinha && s.certas.has(`${ti}:${k}`);
            g.globalAlpha = eMinha || s.modo === 'ouvir' ? 1 : 0.22; g.shadowColor = cor; g.shadowBlur = (viva ? 26 : 8) * dpr;
            const perdida = eMinha && !certa && !s.espera && n.t + JANELA < s.pos;
            g.fillStyle = certa ? '#ffffff' : perdida ? '#ff5d7a' : cor; if (perdida) { g.globalAlpha = 0.55; g.shadowColor = '#ff5d7a'; } g.beginPath(); g.roundRect(x + dpr, y0 + dpr, w - 2 * dpr, Math.max(4 * dpr, y1 - y0 - 2 * dpr), 5 * dpr); g.fill();
            g.shadowBlur = 0;
            if (w > 20 * dpr && y1 - y0 > 18 * dpr) { g.fillStyle = 'rgba(6,12,28,0.85)'; g.font = `700 ${Math.round(11 * dpr)}px Outfit, sans-serif`; g.fillText(nome(n.midi), x + w / 2, Math.min(H, y1) - 5 * dpr);
              const tc = geo.rotulo(geo.dobra(n.midi)); if (tc && y1 - y0 > 36 * dpr) { g.font = `800 ${Math.round(13 * dpr)}px Outfit, sans-serif`; g.fillText(tc, x + w / 2, Math.min(H, y1) - 19 * dpr); } }
          });
        });
        g.globalAlpha = 1;
      }
      const v = 300 * dpr;                                   // o que a pessoa toca sobe das teclas como fita de luz
      s.rastros = s.rastros.filter((r) => r.fim === null || H - ((agora - r.fim) / 1000) * v > 0);
      for (const r of s.rastros) {
        const [x, w] = X(r.midi), y1 = H - (r.fim === null ? 0 : ((agora - r.fim) / 1000) * v), y0 = H - ((agora - r.ini) / 1000) * v;
        const grad = g.createLinearGradient(0, y0, 0, y1); grad.addColorStop(0, 'rgba(255,196,107,0)'); grad.addColorStop(1, 'rgba(255,224,170,0.95)');
        g.shadowColor = '#ffc46b'; g.shadowBlur = 18 * dpr; g.fillStyle = grad; g.beginPath(); g.roundRect(x + 2 * dpr, y0, w - 4 * dpr, y1 - y0, 4 * dpr); g.fill(); g.shadowBlur = 0;
      }
      const brilho = g.createLinearGradient(0, H - 46 * dpr, 0, H); brilho.addColorStop(0, 'rgba(95,224,255,0)'); brilho.addColorStop(1, 'rgba(95,224,255,0.22)');
      g.fillStyle = brilho; g.fillRect(0, H - 46 * dpr, W, 46 * dpr);
      g.restore();
      if (m) pauta(g, m, s.pos, W, Hp, Hq, dpr, X, !!geo);
    };
    // a partitura: rola da direita pra esquerda; quando a nota cruza a linha "cai", a fita dela entra lá embaixo, presa por um fio
    const pauta = (g: CanvasRenderingContext2D, m: Musica, pos: number, W: number, Hp: number, Hq: number, dpr: number, X: (k: number) => number[], cai: boolean) => {
      const p = Hp / 31, y = (d: number) => (42.5 - d) * p, xAgora = W * 0.17, ppx = (W * 0.45) / BATIDAS_NA_TELA, x = (t: number) => xAgora + (t - pos) * ppx, xCai = x(pos + BATIDAS_NA_TELA);
      const fundo = g.createLinearGradient(0, 0, 0, Hp); fundo.addColorStop(0, 'rgba(14,20,48,0.96)'); fundo.addColorStop(1, 'rgba(7,11,28,0.96)');
      g.fillStyle = fundo; g.fillRect(0, 0, W, Hp); g.fillStyle = 'rgba(190,210,255,0.25)'; g.fillRect(0, Hp - dpr, W, dpr);
      g.fillStyle = 'rgba(214,224,255,0.42)'; for (const d of LINHAS) g.fillRect(0, y(d) - dpr / 2, W, dpr);
      const comp = m.compasso ?? 4, ana = m.anacruse ?? 0;
      for (let k = Math.ceil((pos - 3 - ana) / comp); ana + k * comp < pos + W / ppx; k++) { const bx = x(ana + k * comp) - p * 2.2; g.fillRect(bx, y(38), dpr, y(30) - y(38)); g.fillRect(bx, y(26), dpr, y(18) - y(26)); }
      const rx = p * 1.3, ry = p * 0.92, ppb = Hq / BATIDAS_NA_TELA;
      m.trilhas.forEach((tr, ti) => {
        const cor = CORES[ti % CORES.length];
        for (const n of tr.notas) {
          const nx = x(n.t); if (nx < -30 * dpr) continue; if (nx > W + 30 * dpr) break;
          let d = degrau(n.midi); while (d > 44) d -= 7; while (d < 12) d += 7;       // agudo ou grave demais: desenha uma oitava pra dentro, pra não empilhar linhas
          const ny = y(d), viva = n.t <= pos && pos < n.t + n.d, passou = n.t + n.d <= pos, caindo = n.t > pos && n.t <= pos + BATIDAS_NA_TELA;
          if (caindo && cai) {                                  // o fio: da cabeça da nota até a fita que está descendo
            const [kx, kw] = X(n.midi), fx = kx + kw / 2, fy = Hp + Math.max(0, Hq - (n.t + n.d - pos) * ppb), perto = 1 - (n.t - pos) / BATIDAS_NA_TELA;
            g.strokeStyle = cor; g.globalAlpha = 0.5 - 0.35 * perto; g.lineWidth = dpr * 1.2; g.beginPath(); g.moveTo(nx, ny + ry); g.bezierCurveTo(nx, Hp + 6 * dpr, fx, Hp - 18 * dpr, fx, fy); g.stroke();
          }
          g.globalAlpha = passou ? 0.28 : 1; g.strokeStyle = g.fillStyle = viva ? '#ffffff' : cor; g.lineWidth = dpr * 1.4;
          const extras: number[] = []; if (d === 28) extras.push(28); for (let k = 40; k <= d; k += 2) extras.push(k); for (let k = 16; k >= d; k -= 2) extras.push(k);
          for (const k of extras) { g.beginPath(); g.moveTo(nx - rx * 1.7, y(k)); g.lineTo(nx + rx * 1.7, y(k)); g.stroke(); }
          g.shadowColor = cor; g.shadowBlur = (viva ? 18 : 0) * dpr;
          g.beginPath(); g.ellipse(nx, ny, rx, ry, -0.35, 0, Math.PI * 2); if (n.d >= 2) { g.lineWidth = dpr * 1.8; g.stroke(); } else g.fill();
          g.shadowBlur = 0; g.lineWidth = dpr * 1.4;
          if (n.d < 4) {                                     // haste: pra cima na metade de baixo de cada pauta, pra baixo na de cima
            const cima = d < (n.midi >= 60 ? 34 : 22), hx = nx + (cima ? rx * 0.95 : -rx * 0.95), fim = ny + (cima ? -7 : 7) * p;
            g.beginPath(); g.moveTo(hx, ny); g.lineTo(hx, fim); g.stroke();
            for (let k = 0; k < (n.d < 0.5 ? 2 : n.d < 1 ? 1 : 0); k++) { const by = fim + (cima ? 1 : -1) * k * p * 1.6; g.beginPath(); g.moveTo(hx, by); g.quadraticCurveTo(hx + rx * 1.6, by + (cima ? 1 : -1) * p * 1.2, hx + rx * 1.3, by + (cima ? 1 : -1) * p * 3); g.stroke(); }
          }
          if (PRETA[n.midi % 12]) { g.font = `${Math.round(p * 4.2)}px serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('♯', nx - rx * 2.5, ny); }
        }
      });
      g.globalAlpha = 1;
      const mascara = g.createLinearGradient(0, 0, W * 0.1, 0); mascara.addColorStop(0, 'rgba(10,15,38,1)'); mascara.addColorStop(0.62, 'rgba(10,15,38,0.96)'); mascara.addColorStop(1, 'rgba(10,15,38,0)');
      g.fillStyle = mascara; g.fillRect(0, 0, W * 0.1, Hp - dpr);
      g.fillStyle = 'rgba(214,224,255,0.42)'; for (const d of LINHAS) g.fillRect(0, y(d) - dpr / 2, W * 0.07, dpr);
      g.fillStyle = '#e6ecff'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const claves = '"Noto Music", Bravura, Symbola, "Noto Sans Symbols 2", "Noto Sans Symbols2", "Segoe UI Symbol", serif';
      g.font = `${Math.round(p * 13)}px ${claves}`; g.fillText('\u{1D11E}', W * 0.03, y(30) + p * 1.5); g.font = `${Math.round(p * 9)}px ${claves}`; g.fillText('\u{1D122}', W * 0.03, y(20) + p * 0.2);
      g.shadowColor = '#ffc46b'; g.shadowBlur = 12 * dpr; g.fillStyle = '#ffc46b'; g.fillRect(xAgora - dpr, y(40), 2 * dpr, y(16) - y(40)); g.shadowBlur = 0;
      if (cai) { g.setLineDash([4 * dpr, 5 * dpr]); g.strokeStyle = 'rgba(95,224,255,0.55)'; g.lineWidth = dpr; g.beginPath(); g.moveTo(xCai, p); g.lineTo(xCai, Hp - p); g.stroke(); g.setLineDash([]); }
      g.font = `600 ${Math.round(10 * dpr)}px Outfit, sans-serif`; g.textBaseline = 'top'; g.fillStyle = 'rgba(255,196,107,0.9)'; g.fillText('agora', xAgora, 2 * dpr); g.fillStyle = 'rgba(95,224,255,0.8)'; if (cai) g.fillText('cai ↓', xCai, 2 * dpr);
    };
    quadro = requestAnimationFrame(laco); return () => cancelAnimationFrame(quadro);
  }, []);

  const acorde = acordeQueSoa(soando);
  const fala = erro ?? (!pronto ? 'Um instante, aprendiz. Estou afinando o piano.'
    : placar.fim && modo === 'tocar' && !espera ? `Fim! ${placar.certas} de ${placar.total} notas (${Math.round((100 * placar.certas) / Math.max(1, placar.total))}%), maior sequência de ${jogo.melhor}. ${placar.certas / Math.max(1, placar.total) > 0.9 ? 'Isso foi feitiçaria, aprendiz.' : 'Mais uma rodada e essa sequência cresce.'}`
    : placar.fim ? (modo === 'tocar' ? `Para. Você tocou "${musica?.titulo}" inteira: ${placar.certas} de ${placar.total} notas. Isso já é música, e foi você.` : 'Essa foi a música inteira. Quer tentar tocar junto? Eu espero por você em cada nota.')
    : musica && !tocando && e.current.pos <= -2 ? `"${musica.titulo}"${musica.autor ? `, de ${musica.autor}` : ''}. Aperta Tocar pra ouvir${geo ? ', ou escolhe "Tocar junto": aí nada toca sozinho, as notas caem e esperam você.' : `. ${F.dica}`}`
    : musica && modo === 'tocar' && placar.esperando ? 'Estou esperando. Toca a nota que chegou na linha: nada soa sozinho, o som é todo seu.'
    : musica && modo === 'tocar' && !espera && tocando ? (jogo.combo >= 5 ? `${jogo.combo} seguidas! Não para.` : `${placar.certas} certas, ${jogo.perdidas} perdidas. A música não espera: olho na linha.`)
    : musica && modo === 'tocar' ? `${placar.certas} de ${placar.total} notas. Segue a fita que está chegando.`
    : musica ? 'Repara como as notas descem: quanto mais comprida a fita, mais tempo a nota dura.'
    : acorde ? `Isso é um ${acorde}.`
    : soando.length === 1 ? `${nome(soando[0])}.`
    : `Meu palco é seu, aprendiz. Toca qualquer nota, ou abre uma partitura e eu faço as notas caírem pra você. ${F.dica}`);

  return (
    <div className="palco" onContextMenu={(x) => { if ((x.target as Element).closest('input, textarea, a')) return; x.preventDefault(); setMenu({ x: x.clientX, y: x.clientY }); }}>
      {menu && <MenuRapido x={menu.x} y={menu.y} atual={F.id} som={inst} trocar={trocaFrontend} trocarSom={setInst} fechar={() => setMenu(null)} geral={{
        abas, partitura: naEstante, abrirPartitura: (id) => { if (id) void daEstante(id); else livre(); },
        partituras: [{ nome: '', itens: [{ id: '', nome: 'tocar livre (sem partitura)' }] }, ...[['fácil', 'Pra começar'], ['médio', 'Com as duas mãos'], ['difícil', 'De concerto'], ['', 'Guardadas por você']].map(([nv, nome]) => ({ nome, itens: estante.filter((p) => p.nivel === nv).map((p) => ({ id: p.id, nome: `${p.titulo} · ${p.autor.split(' ').at(-1)}` })) })).filter((g) => g.itens.length)],
        acoes: [
          ...(musica ? [{ nome: tocando ? '❚❚ Pausar' : '▶ Tocar', feito: alterna, forte: true }, { nome: '⏮ Do começo', feito: recomecar },
            { nome: 'Ouvir', ativo: modo === 'ouvir', feito: () => { setModo('ouvir'); recomecar(); } },
            ...(geo ? [{ nome: 'Tocar junto', ativo: modo === 'tocar', feito: () => { setModo('tocar'); recomecar(); }, dica: 'As notas caem e esperam você' }] : []),
            ...(modo === 'tocar' ? [{ nome: espera ? 'Seguir direto' : 'Esperar por mim', feito: () => { setEspera(!espera); e.current.espera = !espera; recomecar(); } }] : []),
            { nome: 'Mais devagar', feito: () => setRitmo((r) => Math.max(0.4, Math.round((r - 0.1) * 100) / 100)) }, { nome: 'Mais rápido', feito: () => setRitmo((r) => Math.min(1.5, Math.round((r + 0.1) * 100) / 100)) }] : []),
          { nome: 'Abrir arquivo…', feito: () => arquivo.current?.click(), dica: 'MusicXML ou MIDI' },
          ...(musica ? [{ nome: '✕ Fechar a música', feito: livre }] : []),
        ],
      }} />}
      <aside className="maestra">
        <div className="fala"><b>Lied</b><p>{fala}</p></div>
        <img src="/lied-palco.webp" alt="Lied, a maestra" className={tocando || soando.length ? 'regendo' : ''} />
      </aside>
      <Trilho atual={F.id} trocar={trocaFrontend} />
      <section className="instrumento">
        <div className="barra">
          <label>Som<select value={inst} onChange={(x) => { setInst(x.target.value as InstId); x.target.blur(); }} title={INSTRUMENTOS.find((i) => i.id === inst)?.sobre}>{FAMILIAS.map((fam) => { const os = INSTRUMENTOS.filter((i) => i.familia === fam && (!F.timbres || F.timbres.includes(i.id))); return os.length ? <optgroup key={fam} label={fam}>{os.map((i) => <option key={i.id} value={i.id}>{i.nome}</option>)}</optgroup> : null; })}</select></label>
          {inst === 'amostra' && <Gravador />}
          {F.Barra && <F.Barra />}
          <label>Estante<select value={naEstante} onChange={(x) => { if (x.target.value) void daEstante(x.target.value); else livre(); x.target.blur(); }}>
            <option value="">tocar livre</option>
            {[['fácil', 'Pra começar'], ['médio', 'Com as duas mãos'], ['difícil', 'De concerto'], ['', 'Guardadas por você']].map(([nv, rot]) => {
              const pecas = estante.filter((p) => p.nivel === nv); return pecas.length ? <optgroup key={nv} label={rot}>{pecas.map((p) => <option key={p.id} value={p.id}>{p.titulo} · {p.autor.split(' ').at(-1)}</option>)}</optgroup> : null;
            })}</select></label>
          <button onClick={() => arquivo.current?.click()}>Abrir arquivo…</button>
          <span className="espaco" />
          {musica ? (
            <>
              <div className="pares">
                <button className={modo === 'ouvir' ? 'ativa' : ''} onClick={() => { setModo('ouvir'); recomecar(); }}>Ouvir</button>
                {geo && <button className={modo === 'tocar' ? 'ativa' : ''} onClick={() => { setModo('tocar'); recomecar(); }}>Tocar junto</button>}
              </div>
              {modo === 'tocar' && (
                <div className="pares">
                  <button className={espera ? 'ativa' : ''} onClick={() => { setEspera(true); e.current.espera = true; recomecar(); }} title="A música para em cada nota até você acertar">Espera por mim</button>
                  <button className={!espera ? 'ativa' : ''} onClick={() => { setEspera(false); e.current.espera = false; recomecar(); }} title="A música segue no tempo; nota que passar, passou">Direto</button>
                </div>
              )}
              {modo === 'tocar' && !espera && <span className="combo">{jogo.combo > 1 ? `${jogo.combo}×` : ''}</span>}
              {modo === 'tocar' && musica.trilhas.length > 1 && (
                <label>Eu toco<select value={minha} onChange={(x) => { setMinha(Number(x.target.value)); e.current.minha = Number(x.target.value); recomecar(); }}>{musica.trilhas.map((t, i) => <option key={i} value={i}>{t.nome}</option>)}<option value={-1}>tudo</option></select></label>
              )}
              <label>{Math.round(musica.bpm * ritmo)} bpm<input type="range" min={0.4} max={1.5} step={0.05} value={ritmo} onChange={(x) => setRitmo(Number(x.target.value))} /></label>
              <button onClick={recomecar} title="Voltar pro começo">⏮</button>
              <button className="tocar" onClick={alterna}>{tocando ? '❚❚ Pausar' : '▶ Tocar'}</button>
              <button onClick={livre} title="Fechar a música e tocar livre">✕</button>
            </>
          ) : null}
          <input ref={arquivo} type="file" accept=".musicxml,.xml,.mid,.midi,.mxl" hidden onChange={async (x) => { const f = x.target.files?.[0]; x.target.value = ''; if (f) try { carregar(await abrirArquivo(f)); setNaEstante(''); } catch (err) { setErro(String((err as Error).message)); } }} />
        </div>
        {musica && (
          <div className="trilhas">
            <strong>{musica.titulo}</strong>
            {musica.autor && <small>{musica.autor}</small>}
            {(() => { const p = estante.find((x) => x.id === naEstante); return p?.fonte ? <a href={p.fonte} target="_blank" rel="noreferrer" title={p.licenca}>edição: Mutopia Project</a> : null; })()}
            {musica.trilhas.map((t, i) => <span key={i}><i style={{ background: CORES[i % CORES.length] }} />{t.nome}</span>)}
            <span className="espaco" />
            <button onClick={() => void salvar()} disabled={!!salvo} title="Guarda esta partitura na prateleira do Estúdio">{salvo ? 'Guardada no Estúdio ✓' : 'Guardar no Estúdio'}</button>
          </div>
        )}
        <canvas ref={tela} className="queda" />
        <F.Tela key={`${F.id}-${lo}-${hi}`} ini={lo} fim={hi} timbre={inst} acesas={acesas} aoNota={aoNota} bpm={musica ? musica.bpm * ritmo : undefined} />
      </section>
    </div>
  );
}
