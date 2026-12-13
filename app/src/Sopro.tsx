// O sopro: uma flauta de 7 furos. Quanto mais furos tapados (sempre a partir do primeiro), mais grave a nota: tudo tapado
// é o Dó; tudo aberto, o Dó de cima. Soprar mais forte sobe uma oitava. O som só sai enquanto você sopra.
// Teclado do computador: A S D F J K L tapam os furos, a barra de espaço é o sopro e Shift é o sopro forte.
// Com o mouse, é só segurar na nota da régua de baixo: a flauta mostra a posição dos dedos. E dá pra soprar de verdade
// no microfone: o volume do sopro vira o volume da nota.
import { useEffect, useRef, useState } from 'react';
import { rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { motor } from './motor';
import { nome } from './teoria';

const FUROS = ['KeyA', 'KeyS', 'KeyD', 'KeyF', 'KeyJ', 'KeyK', 'KeyL'];
const ESCALA = [84, 83, 81, 79, 77, 76, 74, 72];              // a nota com 0, 1, 2… 7 furos tapados
const NOTAS = [72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 89, 91, 93, 95, 96];
/** quantos furos tapar (e se sopra forte) pra dar esta nota */
const dedosDe = (m: number) => { const forte = m > 84, k = ESCALA.indexOf(forte ? m - 12 : m); return { k: Math.max(0, k), forte }; };
const dobra = (m: number) => { while (m < 72) m += 12; while (m > 96) m -= 12; return NOTAS.includes(m) ? m : m - 1; };

export function Sopro({ timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota });
  const [, redesenha] = useState(0);
  const [mic, setMic] = useState<'desligado' | 'ligando' | 'ligado' | 'negado'>('desligado');
  const e = useRef({ furos: new Set<string>(), sopro: false, forte: false, soproMic: false, forteMic: false, mouse: null as number | null, soando: null as number | null, raiz: 0 });

  /** quantos furos estão tapados em sequência a partir do primeiro (um furo aberto no meio "vaza" os de baixo) */
  const tapados = () => { let k = 0; while (k < 7 && e.current.furos.has(FUROS[k])) k++; return k; };
  const atualiza = () => {
    const s = e.current, soprando = s.sopro || s.soproMic || s.mouse !== null;
    const alvo = !soprando ? null : s.mouse !== null && !s.sopro && !s.soproMic ? s.mouse : Math.min(96, ESCALA[tapados()] + (s.forte || s.forteMic ? 12 : 0));
    if (alvo === null) { if (s.soando !== null) { toca.desliga(s.soando); toca.continuo('bend', 0); s.soando = null; } }
    else if (s.soando === null) { toca.continuo('bend', 0); toca.liga(alvo, 0.85); s.raiz = s.soando = alvo; }
    else if (alvo !== s.soando) { toca.continuo('bend', alvo - s.raiz); toca.desliza(s.soando, alvo); s.soando = alvo; }      // trocar os dedos sem parar de soprar: a nota muda ligada
    redesenha((n) => n + 1);
  };
  useTeclas((c) => {
    const s = e.current;
    if (c === 'Space') s.sopro = true; else if (c === 'ShiftLeft' || c === 'ShiftRight') s.forte = true; else if (FUROS.includes(c)) s.furos.add(c); else return false;
    atualiza(); return true;
  }, (c) => { const s = e.current; if (c === 'Space') s.sopro = false; else if (c.startsWith('Shift')) s.forte = false; else s.furos.delete(c); atualiza(); });

  useEffect(() => {
    if (mic !== 'ligando') return;
    let vivo = true, quadro = 0, parar = () => {};
    motor.microfone().then((m) => {
      if (!vivo) { m.parar(); return; }
      parar = m.parar; setMic('ligado');
      const ouve = () => {
        quadro = requestAnimationFrame(ouve); const n = m.nivel(), s = e.current, sopra = n > (s.soproMic ? 0.025 : 0.05), forte = n > 0.3;      // liga num nível, desliga num mais baixo: não fica piscando
        if (sopra) toca.continuo('volume', Math.min(1, 0.25 + n * 4));
        if (sopra !== s.soproMic || forte !== s.forteMic) { s.soproMic = sopra; s.forteMic = forte; if (!sopra) toca.continuo('volume', 1); atualiza(); }
      };
      ouve();
    }).catch(() => { if (vivo) setMic('negado'); });
    return () => { vivo = false; cancelAnimationFrame(quadro); parar(); e.current.soproMic = false; toca.continuo('volume', 1); };
  }, [mic === 'desligado' || mic === 'negado']);

  const s = e.current, mostra = s.soando !== null && s.mouse !== null ? dedosDe(s.soando) : { k: tapados(), forte: s.forte || s.forteMic };
  return (
    <div className="sopro">
      <div className={`flauta ${s.soando !== null ? 'soprando' : ''}`}>
        <span className="bocal">{s.soando !== null ? (mostra.forte ? 'sopro forte' : 'sopro') : 'espaço = soprar'}</span>
        {FUROS.map((c, i) => <i key={c} className={i < mostra.k ? 'tapado' : s.furos.has(c) ? 'vazando' : ''}><span className="letra">{rotuloDoCodigo(c)}</span></i>)}
        <button className={mic === 'ligado' ? 'ativa' : ''} onClick={(x) => { setMic(mic === 'ligado' || mic === 'ligando' ? 'desligado' : 'ligando'); x.currentTarget.blur(); }} title="Sopra no microfone em vez de apertar espaço. Use fone de ouvido, pra o som não voltar pro microfone.">
          {mic === 'ligado' ? '🎤 soprando no microfone' : mic === 'ligando' ? '🎤 ligando…' : mic === 'negado' ? '🎤 o navegador não liberou' : '🎤 soprar no microfone'}
        </button>
      </div>
      <div className="regua">
        {NOTAS.map((m) => {
          const d = dedosDe(m);
          return (
            <div key={m} className={`nota-de-sopro ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`} style={acesas?.get(m) ? ({ '--cor': acesas.get(m) } as React.CSSProperties) : undefined}
              onPointerDown={(ev) => { ev.preventDefault(); ev.currentTarget.releasePointerCapture?.(ev.pointerId); s.mouse = m; atualiza(); }}
              onPointerEnter={(ev) => { if (ev.buttons && s.mouse !== null) { s.mouse = m; atualiza(); } }}
              onPointerUp={() => { s.mouse = null; atualiza(); }}>
              <b>{nome(m)}{m >= 84 ? <sup>•</sup> : null}</b><small>{'●'.repeat(d.k)}{'○'.repeat(7 - d.k)}</small>{d.forte ? <em>forte</em> : null}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export const sopro: Frontend = {
  id: 'sopro', nome: 'Sopro', sobre: 'flauta de 7 furos; dá pra soprar no microfone', Tela: Sopro, padrao: 'flauta',
  timbres: ['flauta', 'teremim', 'violino', 'coro', 'orgao', 'tubos', 'sanfona', 'metais', 'chip', 'supersaw', 'arco'],
  geometria() {
    return { notas: NOTAS, raia: (m) => { const i = NOTAS.indexOf(m); return i < 0 ? null : [i / NOTAS.length, (i + 1) / NOTAS.length]; }, dobra, rotulo: (m) => { const d = dedosDe(m); return `${d.k} furo${d.k === 1 ? '' : 's'}${d.forte ? ' ⇧' : ''}`; }, escura: (m) => NOTAS.indexOf(m) % 2 === 1, marca: (m) => m % 12 === 0 };
  },
  dica: 'Tapa os furos com A S D F J K L, sempre a partir do primeiro: quanto mais furos, mais grave. Segura a barra de espaço pra soprar, e Shift pro sopro forte (uma oitava acima). Com o mouse, segura na nota da régua. O botão do microfone deixa você soprar de verdade.',
};
