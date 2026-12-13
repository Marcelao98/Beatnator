// A sanfona: a mão direita toca o teclado; a esquerda aperta os botões de baixo, e cada botão já é uma nota grave ou um
// acorde inteiro (por isso uma pessoa só faz o acompanhamento todo). Os botões vão em quintas, como na sanfona de
// verdade: vizinhos combinam. Três fileiras: o baixo, o acorde maior e o acorde menor.
// Teclado do computador: Z X C V… e Q W E R… são o teclado; no teclado numérico, 1 a 8 tocam baixo + acorde maior da
// coluna (com Shift, o menor).
import { useRef } from 'react';
import { rotuloDoCodigo, useTeclas, useTocador, type Frontend, type PropsDeTela } from './instrumento';
import { Manual, SEMITOM, geometriaDeTeclas } from './Teclado';
import { NOMES } from './teoria';

const LADO = 0.3;                                            // a fração da largura que os baixos ocupam
const COLUNAS = [3, 10, 5, 0, 7, 2, 9, 4];                   // Mi♭ Si♭ Fá Dó Sol Ré Lá Mi: cada um uma quinta acima do anterior
const FILEIRAS: { nome: string; notas: (pc: number) => number[]; sufixo: string }[] = [
  { nome: 'baixo', notas: (pc) => [36 + pc], sufixo: '' },
  { nome: 'maior', notas: (pc) => [48 + pc, 52 + pc, 55 + pc], sufixo: 'M' },
  { nome: 'menor', notas: (pc) => [48 + pc, 51 + pc, 55 + pc], sufixo: 'm' },
];
const baseDe = (ini: number) => Math.ceil(ini / 12) * 12;
const teclaDe = (ini: number, m: number) => { for (const [c, st] of SEMITOM) if (!['Comma', 'KeyL', 'Period'].includes(c) && baseDe(ini) + st === m) return rotuloDoCodigo(c); return null; };

export function Sanfona({ ini, fim, timbre, acesas, aoNota }: PropsDeTela) {
  const direita = useTocador({ timbre, aoNota }), esquerda = useTocador({ timbre });      // os baixos não contam no "tocar junto"
  const e = useRef({ ini, fim, teclas: new Map<string, number[]>() }); Object.assign(e.current, { ini, fim });
  const aperta = (notas: number[]) => { for (const m of notas) esquerda.liga(m, 0.7); };
  const solta = (notas: number[]) => { for (const m of notas) esquerda.desliga(m); };
  useTeclas((c, ev) => {
    const s = e.current, num = /^Numpad([1-8])$/.exec(c);
    if (num) { const pc = COLUNAS[Number(num[1]) - 1], notas = [...FILEIRAS[0].notas(pc), ...FILEIRAS[ev.shiftKey ? 2 : 1].notas(pc)]; s.teclas.set(c, notas); aperta(notas); return true; }
    const st = SEMITOM.get(c); if (st === undefined || ['Comma', 'KeyL', 'Period'].includes(c) || baseDe(s.ini) + st > s.fim) return false;
    s.teclas.set(c, [-(baseDe(s.ini) + st)]); direita.liga(baseDe(s.ini) + st, 0.8); return true;
  }, (c) => { const n = e.current.teclas.get(c); if (!n) return; e.current.teclas.delete(c); if (n[0] < 0) direita.desliga(-n[0]); else solta(n); });
  return (
    <div className="sanfona">
      <div className="baixos">
        {FILEIRAS.map((f) => COLUNAS.map((pc, col) => {
          const notas = f.notas(pc);
          return (
            <button key={`${f.nome}-${pc}`} className={`${f.nome} ${notas.every((m) => esquerda.apertadas.has(m)) ? 'apertada' : ''}`} title={f.nome === 'baixo' ? `baixo de ${NOMES[pc]}` : `acorde de ${NOMES[pc]} ${f.nome}${f.nome === 'maior' ? ` (teclado numérico ${col + 1})` : ''}`}
              onPointerDown={(ev) => { ev.preventDefault(); aperta(notas); }} onPointerUp={() => solta(notas)} onPointerLeave={() => solta(notas)} onPointerCancel={() => solta(notas)}>
              {NOMES[pc]}{f.sufixo === 'm' ? 'm' : ''}
            </button>
          );
        }))}
      </div>
      <div className="fole" />
      <div className="mao-direita"><Manual ini={ini} fim={fim} toca={direita} acesas={acesas} rotulo={(m) => teclaDe(ini, m)} /></div>
    </div>
  );
}

export const sanfona: Frontend = {
  id: 'sanfona', nome: 'Sanfona', sobre: 'teclado numa mão, baixos e acordes na outra', Tela: Sanfona, padrao: 'sanfona',
  timbres: ['sanfona', 'orgao', 'tubos', 'flauta', 'violino', 'arco', 'chip', 'supersaw', 'pad', 'metais', 'coro', 'amostra'],
  faixa: (lo, hi) => (hi - lo > 36 ? [53, 89] : [lo, hi]),
  geometria: (ini, fim) => geometriaDeTeclas(ini, fim, LADO + 0.03, (m) => teclaDe(ini, m)),
  dica: 'A direita toca o teclado (Z X C V… e Q W E R…). Os botões da esquerda são o acompanhamento: a fileira de cima é o baixo, a do meio o acorde maior e a de baixo o menor. Botões vizinhos combinam entre si. No teclado numérico, 1 a 8 tocam baixo e acorde juntos.',
};
