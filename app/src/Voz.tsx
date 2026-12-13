// A voz: canta (ou assobia) no microfone e a nota que você cantou vira o instrumento escolhido. O ponto mostra onde a sua
// voz está; em "afinado" o som gruda na nota mais próxima, em "livre" ele segue a voz do jeito que ela vai.
// Como as notas valem em qualquer oitava (a voz é dobrada pra faixa da tela), dá pra "tocar junto" cantando.
// Use fone de ouvido: sem ele, o som das caixas volta pro microfone e o instrumento escuta a si mesmo.
import { useEffect, useRef, useState } from 'react';
import { geometriaCromatica, guardado, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { motor } from './motor';
import { PRETA, nome } from './teoria';

type Modo = 'afinado' | 'livre';
const MODO = guardado<Modo>('beatnator-voz', 'afinado', ['afinado', 'livre']);

export function Voz({ ini, fim, timbre, acesas, aoNota }: PropsDeTela) {
  const toca = useTocador({ timbre, aoNota }), modo = MODO.usar(), N = fim - ini + 1;
  const [mic, setMic] = useState<'desligado' | 'ligando' | 'ligado' | 'negado'>('desligado');
  const [ponto, setPonto] = useState<number | null>(null);
  const e = useRef({ atual: null as number | null, raiz: 0, mudo: 0, modo, ini, fim }); Object.assign(e.current, { modo, ini, fim });

  useEffect(() => {
    if (mic !== 'ligando') return;
    let vivo = true, quadro = 0, parar = () => {};
    motor.microfone().then((m) => {
      if (!vivo) { m.parar(); return; }
      parar = m.parar; setMic('ligado');
      const ouve = () => {
        quadro = requestAnimationFrame(ouve); const s = e.current; let x = m.altura();
        if (x === null) { if (s.atual !== null && ++s.mudo > 7) { toca.desliga(s.atual); toca.continuo('bend', 0); s.atual = null; setPonto(null); } return; }
        while (x < s.ini - 0.5) x += 12; while (x > s.fim + 0.5) x -= 12;      // a voz vale em qualquer oitava: cai na faixa da tela
        s.mudo = 0; setPonto(x);
        if (s.atual === null) { const nota = Math.round(x); toca.continuo('bend', s.modo === 'livre' ? x - nota : 0); toca.liga(nota, 0.85); s.raiz = s.atual = nota; return; }
        const nota = Math.abs(x - s.atual) > 0.65 ? Math.round(x) : s.atual;      // só muda de nota quando a voz passou bem da metade do caminho: não fica tremendo entre duas
        toca.continuo('bend', (s.modo === 'livre' ? x : nota) - s.raiz);
        if (nota !== s.atual) { toca.desliza(s.atual, nota); s.atual = nota; }
      };
      ouve();
    }).catch(() => { if (vivo) setMic('negado'); });
    return () => { vivo = false; cancelAnimationFrame(quadro); parar(); const s = e.current; if (s.atual !== null) { toca.desliga(s.atual); s.atual = null; } toca.continuo('bend', 0); setPonto(null); };
  }, [mic === 'desligado' || mic === 'negado']);

  const notas: number[] = []; for (let m = ini; m <= fim; m++) notas.push(m);
  return (
    <div className="voz">
      {notas.map((m) => (
        <div key={m} className={`faixa ${PRETA[((m % 12) + 12) % 12] ? 'escura' : ''} ${toca.apertadas.has(m) ? 'apertada' : ''} ${acesas?.has(m) ? 'acesa' : ''}`} style={acesas?.get(m) ? ({ '--cor': acesas.get(m) } as React.CSSProperties) : undefined}>
          {!PRETA[((m % 12) + 12) % 12] ? <span>{nome(m)}</span> : null}
        </div>
      ))}
      {ponto !== null && <i className="ponto" style={{ left: `${((ponto - ini + 0.5) / N) * 100}%`, top: '45%' }} />}
      <div className="microfone">
        <button className={mic === 'ligado' ? 'ativa' : 'tocar'} onClick={(x) => { setMic(mic === 'ligado' || mic === 'ligando' ? 'desligado' : 'ligando'); x.currentTarget.blur(); }}>
          {mic === 'ligado' ? '🎤 ouvindo… (clica pra desligar)' : mic === 'ligando' ? '🎤 ligando…' : mic === 'negado' ? '🎤 o navegador não liberou o microfone' : '🎤 Ligar o microfone e cantar'}
        </button>
        {mic !== 'ligado' && <small>use fone de ouvido, pra o som não voltar pro microfone</small>}
      </div>
    </div>
  );
}

function BarraDaVoz() {
  const v = MODO.usar();
  return <label title="Afinado: o som gruda na nota mais próxima da sua voz. Livre: segue a voz como ela vai, com escorregões e tudo.">Voz<select value={v} onChange={(x) => { MODO.por(x.target.value as Modo); x.target.blur(); }}><option value="afinado">afinado (gruda na nota)</option><option value="livre">livre (segue a voz)</option></select></label>;
}

export const voz: Frontend = {
  id: 'voz', nome: 'Voz', sobre: 'canta e a nota vira instrumento', Tela: Voz, Barra: BarraDaVoz, padrao: 'violino',
  timbres: ['violino', 'arco', 'coro', 'flauta', 'teremim', 'solo', 'orgao', 'tubos', 'sanfona', 'supersaw', 'pad', 'metais', 'chip', 'acid', 'reese'],
  faixa: (lo, hi) => (hi - lo > 24 ? [48, 72] : [lo, hi]),
  geometria: geometriaCromatica,
  dica: 'Liga o microfone e canta, ou assobia: a nota que sair vira o instrumento escolhido, e o ponto mostra onde a sua voz está. Vale em qualquer oitava. Use fone de ouvido, senão o som volta pro microfone.',
};
