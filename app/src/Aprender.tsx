import { useEffect, useRef, useState } from 'react';
import { frontend } from './frontends';
import { motor } from './motor';
import { PRETA, nome } from './teoria';

const INI = 60, FIM = 84;
// as lições são de piano: usam o teclado, mas pelo contrato de instrumento, como qualquer outro
const F = frontend('teclado'), teclaDe = (m: number) => F.geometria(INI, FIM, 'piano')!.rotulo(m);

type Passo =
  | { tipo: 'fala'; texto: string }
  | { tipo: 'nota'; texto: string; midi: number }
  | { tipo: 'acorde'; texto: string; midis: number[]; depois?: string };
type Licao = { id: string; titulo: string; resumo: string; passos: Passo[] };

const seq = (texto: string, midis: number[]): Passo[] => midis.map((midi, i) => ({ tipo: 'nota', texto: i === 0 ? texto : `Agora ${nome(midi)}.`, midi }));

const LICOES: Licao[] = [
  { id: 'teclas', titulo: 'As sete notas', resumo: 'Onde mora cada nota nas teclas brancas', passos: [
    { tipo: 'fala', texto: 'Bem-vindo ao meu palco, aprendiz. Toda música que você conhece é feita com as mesmas sete notas, repetidas pra cima e pra baixo. Vamos achar cada uma. Pode clicar nas teclas ou usar o teclado do computador: embaixo do piano eu digo qual letra apertar.' },
    ...seq('Começa pelo Dó. Ele fica sempre à esquerda de um par de teclas pretas. Está aceso pra você.', [60, 62, 64, 65, 67, 69, 71, 72]),
    { tipo: 'fala', texto: 'Dó, Ré, Mi, Fá, Sol, Lá, Si, e de novo Dó. Reparou que o último Dó soa igual ao primeiro, só que mais agudo? Essa distância se chama oitava. É o mesmo ingrediente, numa prateleira mais alta.' },
  ] },
  { id: 'pretas', titulo: 'As teclas pretas', resumo: 'Sustenido: meio passo pra cima', passos: [
    { tipo: 'fala', texto: 'As teclas pretas são as notas que ficam no meio do caminho entre duas brancas. A que fica logo depois do Dó se chama Dó sustenido, escrito Dó♯: "um pouquinho acima do Dó".' },
    ...seq('Toca o Dó♯: a preta logo à direita do Dó.', [61, 66, 70]),
    { tipo: 'fala', texto: 'Brancas mais pretas dão doze notas. De uma pra vizinha, o pulo se chama semitom: é o menor passo que existe no piano. Guarda essa palavra, ela volta.' },
  ] },
  { id: 'acordes', titulo: 'O primeiro acorde', resumo: 'Três notas juntas: uma sim, uma não', passos: [
    { tipo: 'fala', texto: 'Agora o feitiço mais usado da música. Três notas ao mesmo tempo, pulando uma tecla branca entre elas: uma sim, uma não, uma sim. Isso é um acorde.' },
    { tipo: 'acorde', texto: 'Toca Dó, Mi e Sol. Pode ser uma de cada vez: quando eu tiver as três, toco elas juntas pra você.', midis: [60, 64, 67], depois: 'Isso é o acorde de Dó maior. É o tijolo de quase toda música que você já ouviu.' },
    { tipo: 'acorde', texto: 'Mesma receita começando no Lá: Lá, Dó e Mi.', midis: [69, 72, 76], depois: 'Lá menor. Ouviu como esse é mais sombrio? Já já eu conto por quê.' },
    { tipo: 'acorde', texto: 'Agora no Fá: Fá, Lá e Dó.', midis: [65, 69, 72] },
    { tipo: 'acorde', texto: 'E no Sol: Sol, Si e Ré.', midis: [67, 71, 74], depois: 'Dó, Lá menor, Fá, Sol. Com esses quatro acordes, nessa ordem, existem milhares de músicas famosas. Você acabou de aprender todas elas de uma vez.' },
  ] },
  { id: 'maior-menor', titulo: 'Maior e menor', resumo: 'Uma nota só muda o clima inteiro', passos: [
    { tipo: 'fala', texto: 'Por que um acorde soa alegre e outro triste? Por causa da nota do meio. Vou te mostrar com o mesmo acorde, mudando só ela.' },
    { tipo: 'acorde', texto: 'Dó maior de novo: Dó, Mi e Sol.', midis: [60, 64, 67] },
    { tipo: 'acorde', texto: 'Agora desce a do meio um semitom: Dó, Ré♯ e Sol. O Ré♯ é a preta logo à esquerda do Mi.', midis: [60, 63, 67], depois: 'Ouviu? Mudou uma nota só. Com a do meio mais alta, soa aberto: maior. Com ela mais baixa, soa triste: menor. Quase todo clima de música começa nessa escolha.' },
  ] },
  { id: 'alegria', titulo: 'Sua primeira melodia', resumo: 'A Ode à Alegria, de Beethoven, em 15 notas', passos: [
    { tipo: 'fala', texto: 'Hora de tocar uma música de verdade. Essa tem duzentos anos e usa só cinco notas vizinhas: a Ode à Alegria, do Beethoven. Segue a tecla acesa.' },
    ...seq('Começa no Mi, duas vezes.', [64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64, 64, 62, 62]),
    { tipo: 'fala', texto: 'Para. Você acabou de tocar Beethoven. Repara: a melodia anda quase sempre pra tecla do lado. Melodia boa costuma ser assim, passo a passo, com um pulo de vez em quando pra dar susto. Agora vai na aba Criar e faz a sua.' },
  ] },
];

const CHAVE = 'beatnator-licoes-1';

export function Aprender({ irCriar }: { irCriar: () => void }) {
  const [feitasLic, setFeitasLic] = useState<string[]>(() => { try { return JSON.parse(localStorage.getItem(CHAVE) ?? '[]'); } catch { return []; } });
  const [li, setLi] = useState(() => Math.max(0, LICOES.findIndex((l) => !feitasLic.includes(l.id))));
  const [pi, setPi] = useState(0);
  const [juntadas, setJuntadas] = useState<number[]>([]);
  const [aviso, setAviso] = useState<{ texto: string; bom: boolean } | null>(null);
  const [espera, setEspera] = useState<string | null>(null);     // fala de depois do acorde, antes de seguir
  useEffect(() => localStorage.setItem(CHAVE, JSON.stringify(feitasLic)), [feitasLic]);

  const licao = LICOES[li], passo = licao.passos[pi], ultimo = pi === licao.passos.length - 1;
  const abrir = (i: number) => { setLi(i); setPi(0); setJuntadas([]); setAviso(null); setEspera(null); };
  const avancar = () => {
    setJuntadas([]); setAviso(null); setEspera(null);
    if (!ultimo) { setPi(pi + 1); return; }
    if (!feitasLic.includes(licao.id)) setFeitasLic([...feitasLic, licao.id]);
    if (li < LICOES.length - 1) abrir(li + 1); else irCriar();
  };

  const tocou = (m: number) => {
    if (espera || passo.tipo === 'fala') return;
    if (passo.tipo === 'nota') {
      if (m === passo.midi) { setAviso({ texto: `Isso. Essa é ${nome(m)}.`, bom: true }); window.setTimeout(avancar, 260); }
      else setAviso({ texto: `Essa é ${nome(m)}. ${nome(passo.midi)} fica mais pra ${passo.midi > m ? 'direita' : 'esquerda'}. Tenta de novo, sem pressa.`, bom: false });
      return;
    }
    if (!passo.midis.includes(m)) { setAviso({ texto: `${nome(m)} não entra nesse acorde. Procura as teclas acesas.`, bom: false }); return; }
    const novas = juntadas.includes(m) ? juntadas : [...juntadas, m];
    setJuntadas(novas); setAviso(null);
    if (novas.length === passo.midis.length) {
      window.setTimeout(() => { const t = motor.agora() + 0.02; for (const m of passo.midis) motor.notaDe('piano', m, t, 1.6, 0.75); }, 350);
      if (passo.depois) setEspera(passo.depois); else window.setTimeout(avancar, 1500);
    }
  };

  const alvo = espera || passo.tipo === 'fala' ? [] : passo.tipo === 'nota' ? [passo.midi] : passo.midis;

  // as notas da aula caindo: cada passo tocável é uma fita; ela desce até a linha e ESPERA a pessoa acertar
  const tela = useRef<HTMLCanvasElement>(null);
  const tocaveis = licao.passos.flatMap((x, i) => (x.tipo === 'fala' ? [] : [{ i, midis: x.tipo === 'nota' ? [x.midi] : x.midis }]));
  const naFrente = tocaveis.filter((x) => x.i < pi).length + (espera ? 1 : 0);
  const d = useRef({ tocaveis, alvo: naFrente, pos: naFrente - 3, juntadas, li }); Object.assign(d.current, { tocaveis, alvo: naFrente, juntadas });
  if (d.current.li !== li) { d.current.li = li; d.current.pos = -3; }
  useEffect(() => {
    let q = 0, antes = performance.now();
    const laco = (agora: number) => {
      q = requestAnimationFrame(laco);
      const cv = tela.current; if (!cv) return;
      const s = d.current, dt = Math.min(0.1, (agora - antes) / 1000); antes = agora; s.pos += (s.alvo - s.pos) * Math.min(1, dt * 7);
      const dpr = window.devicePixelRatio || 1, W = Math.round(cv.clientWidth * dpr), H = Math.round(cv.clientHeight * dpr);
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      const g = cv.getContext('2d')!, geo = F.geometria(INI, FIM, 'piano')!, ppb = H / 4.5; g.clearRect(0, 0, W, H);
      for (let k = INI; k <= FIM; k++) {
        const [a, b] = geo.raia(k)!;
        if (PRETA[k % 12]) { g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(a * W, 0, (b - a) * W, H); }
        if (k % 12 === 0) { g.fillStyle = 'rgba(190,210,255,0.13)'; g.fillRect(a * W, 0, Math.max(1, dpr), H); }
      }
      g.textAlign = 'center'; g.textBaseline = 'bottom'; g.font = `700 ${Math.round(13 * dpr)}px Outfit, sans-serif`;
      s.tocaveis.forEach((t, ordem) => {
        const y1 = H - (ordem - s.pos) * ppb, y0 = y1 - ppb * 0.78; if (y0 > H + 4 || y1 < 0) return;
        const naLinha = ordem === s.alvo;
        for (const m of t.midis) {
          const [a, b] = geo.raia(m)!, x = a * W, w = (b - a) * W, feita = naLinha && s.juntadas.includes(m), cor = feita ? '#5fe0ff' : naLinha ? '#ffc46b' : '#7fa8ff';
          g.shadowColor = cor; g.shadowBlur = (naLinha ? 28 : 8) * dpr; g.globalAlpha = naLinha ? 1 : 0.75; g.fillStyle = cor;
          g.beginPath(); g.roundRect(x + 2 * dpr, y0, w - 4 * dpr, y1 - y0 - 3 * dpr, 6 * dpr); g.fill(); g.shadowBlur = 0; g.globalAlpha = 1;
          g.fillStyle = 'rgba(6,12,28,0.9)'; g.fillText(nome(m), x + w / 2, y1 - 9 * dpr);
          const tc = teclaDe(m); if (tc) { g.font = `800 ${Math.round(17 * dpr)}px Outfit, sans-serif`; g.fillText(tc, x + w / 2, y1 - 27 * dpr); g.font = `700 ${Math.round(13 * dpr)}px Outfit, sans-serif`; }
        }
      });
      const brilho = g.createLinearGradient(0, H - 46 * dpr, 0, H); brilho.addColorStop(0, 'rgba(95,224,255,0)'); brilho.addColorStop(1, 'rgba(95,224,255,0.22)');
      g.fillStyle = brilho; g.fillRect(0, H - 46 * dpr, W, 46 * dpr);
    };
    q = requestAnimationFrame(laco); return () => cancelAnimationFrame(q);
  }, []);

  return (
    <div className="palco aulas">
      <aside className="maestra">
        <div className="fala">
          <b>Lied</b>
          <p>{espera ?? passo.texto}</p>
          {aviso && !espera && <p className={aviso.bom ? 'bom' : 'quase'}>{aviso.texto}</p>}
          {(passo.tipo === 'fala' || espera) && (
            <button className="primario" onClick={avancar}>{ultimo && li === LICOES.length - 1 ? 'Ir criar' : ultimo ? 'Próxima aula' : 'Continuar'}</button>
          )}
        </div>
        <img src="/lied-palco.webp" alt="Lied, a maestra" className={aviso?.bom || espera ? 'regendo' : ''} />
      </aside>
      <section className="instrumento">
        <div className="barra licoes">
          {LICOES.map((l, i) => (
            <button key={l.id} className={i === li ? 'ativa' : ''} onClick={() => abrir(i)} title={l.resumo}>
              <span className="selo">{feitasLic.includes(l.id) ? '★' : i + 1}</span>{l.titulo}
            </button>
          ))}
        </div>
        <div className="trilha">{licao.passos.map((_, i) => <i key={i} className={i < pi ? 'ok' : i === pi ? 'agora' : ''} />)}</div>
        <p className="rodape">{alvo.length ? <>No teclado do computador: {alvo.map((m) => <kbd key={m}>{teclaDe(m)}</kbd>)}</> : 'Cada tecla branca é uma letra do teclado do computador; com Shift sai a preta à direita dela.'}</p>
        <canvas ref={tela} className="queda" />
        <F.Tela ini={INI} fim={FIM} timbre="piano" alvo={alvo} feitas={juntadas} aoNota={(m, on) => { if (on) tocou(m); }} />
      </section>
    </div>
  );
}
