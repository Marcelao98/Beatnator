// O órgão: dois teclados (manuais) e nove puxadores (registros). Cada puxador soma um harmônico à nota, como os tubos de
// tamanhos diferentes de um órgão: puxar mais = mais daquele harmônico. O teclado de cima soa uma oitava acima do de baixo.
// Os puxadores valem pro som "Órgão"; com outro som, os dois teclados tocam esse som em duas oitavas.
// Teclado do computador: Z X C V B N M (com S D G H J de pretas) é o teclado de baixo; Q W E R T Y U (com 2 3 5 6 7), o de cima.
import { useRef, useState } from 'react';
import { rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela, type Tocador } from './instrumento';
import { motor } from './motor';
import { Manual, SEMITOM, geometriaDeTeclas } from './Teclado';

const LADO = 0.22;                                           // a fração da largura que os puxadores ocupam, à esquerda dos teclados
const PES = ["16'", "5⅓'", "8'", "4'", "2⅔'", "2'", "1⅗'", "1⅓'", "1'"];
const baseDe = (ini: number) => Math.ceil(ini / 12) * 12;
/** a tecla do computador de uma nota: a fileira de baixo (Z…) pro teclado de baixo, a de cima (Q…) pro de cima */
const teclaDe = (ini: number, m: number, cima: boolean) => { for (const [c, st] of SEMITOM) if ((cima ? st >= 12 && !['Comma', 'KeyL', 'Period'].includes(c) : st < 12 || ['Comma', 'KeyL', 'Period'].includes(c)) && baseDe(ini) + (cima ? st - 12 : st) === m) return rotuloDoCodigo(c); return null; };

export function Orgao({ ini, fim, timbre, acesas, aoNota }: PropsDeTela) {
  const baixo = useTocador({ timbre, aoNota }), cima = useTocador({ timbre, aoNota, transpor: 12 });
  const [reg, setReg] = useState(() => [...motor.registros]);
  const e = useRef({ ini, fim, teclas: new Map<string, [Tocador, number]>() }); Object.assign(e.current, { ini, fim });
  useTeclas((c) => {
    const st = SEMITOM.get(c), s = e.current; if (st === undefined) return false;
    const noDeCima = st >= 12 && !['Comma', 'KeyL', 'Period'].includes(c), m = baseDe(s.ini) + (noDeCima ? st - 12 : st); if (m > s.fim) return false;
    const t = noDeCima ? cima : baixo; s.teclas.set(c, [t, m]); t.liga(m, 0.8); return true;
  }, (c) => { const x = e.current.teclas.get(c); if (x) { e.current.teclas.delete(c); x[0].desliga(x[1]); } });
  const puxa = (i: number, v: number) => { const n = reg.map((r, k) => (k === i ? v : r)); motor.registros = n; setReg(n); };
  return (
    <div className="orgao">
      <div className={`registros ${timbre === 'orgao' ? '' : 'apagados'}`} title={timbre === 'orgao' ? 'Cada puxador soma um harmônico: o número é o tamanho do tubo, em pés. Quanto menor o tubo, mais agudo.' : 'Os puxadores só valem pro som Órgão'}>
        {reg.map((r, i) => (
          <label key={i} className={[1, 4, 6, 7].includes(i) ? 'preto' : i === 0 ? 'marrom' : 'branco'}>
            <input type="range" min={0} max={8} step={1} value={r} onChange={(x) => puxa(i, Number(x.target.value))} />
            <b>{r}</b><small>{PES[i]}</small>
          </label>
        ))}
      </div>
      <div className="manuais">
        <Manual ini={ini} fim={fim} toca={cima} acesas={acesas} rotulo={(m) => teclaDe(ini, m, true)} oitava={1} />
        <Manual ini={ini} fim={fim} toca={baixo} acesas={acesas} rotulo={(m) => teclaDe(ini, m, false)} />
      </div>
    </div>
  );
}

export const orgao: Frontend = {
  id: 'orgao', nome: 'Órgão', sobre: 'dois teclados e puxadores', Tela: Orgao, padrao: 'orgao',
  timbres: ['orgao', 'tubos', 'sanfona', 'rhodes', 'piano', 'cravo', 'pad', 'supersaw', 'coro', 'arco', 'metais', 'flauta', 'chip', 'sino', 'amostra'],
  faixa: (lo, hi) => (hi - lo > 36 ? [48, 84] : [lo, hi]),
  geometria: (ini, fim) => geometriaDeTeclas(ini, fim, LADO, (m) => teclaDe(ini, m, false) ?? teclaDe(ini, m, true)),
  dica: 'São dois teclados: o de cima soa uma oitava acima. Os nove puxadores da esquerda montam o som do órgão: cada um soma um harmônico, e puxar tudo dá o órgão cheio. No teclado do computador, Z X C V… toca o de baixo e Q W E R… o de cima.',
};
