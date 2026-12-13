import type { Modo } from './teoria';

export type Kit = 'trance' | 'retro' | 'piano';
export type Peca = 'bumbo' | 'caixa' | 'chimbal' | 'palma';
export const PECAS: { id: Peca; nome: string }[] = [
  { id: 'chimbal', nome: 'Chimbal' }, { id: 'palma', nome: 'Palma' }, { id: 'caixa', nome: 'Caixa' }, { id: 'bumbo', nome: 'Bumbo' },
];
/** p = posição em colcheias (8 por compasso), d = duração em colcheias, g = grau da escala (0 = tônica, 14 = duas oitavas acima) */
export type Nota = { p: number; d: number; g: number };
export type Camada = 'melodia' | 'acordes' | 'baixo' | 'bateria';

export type Projeto = {
  nome: string; bpm: number; tom: number; modo: Modo; kit: Kit;
  acordes: number[];                       // um grau por compasso (8 compassos)
  melodia: Nota[];
  bateria: Record<Peca, boolean[]>;        // um compasso de 16 passos, repetido
  mudo: Record<Camada, boolean>;
};

export const COMPASSOS = 8, GRAUS = 15;

export const PROGRESSOES: { nome: string; clima: string; modo: Modo; graus: number[] }[] = [
  { nome: 'Hino', clima: 'épico, de punho no ar', modo: 'menor', graus: [0, 5, 2, 6, 0, 5, 2, 6] },
  { nome: 'Aventura', clima: 'correndo pra algum lugar', modo: 'menor', graus: [0, 3, 6, 2, 0, 3, 6, 4] },
  { nome: 'Sombria', clima: 'tensa, de chefão', modo: 'menor', graus: [0, 0, 5, 4, 0, 0, 5, 6] },
  { nome: 'Feliz', clima: 'sol na cara', modo: 'maior', graus: [0, 4, 5, 3, 0, 4, 5, 3] },
  { nome: 'Saudade', clima: 'doce e meio triste', modo: 'maior', graus: [5, 3, 0, 4, 5, 3, 0, 4] },
  { nome: 'Vitória', clima: 'tela de fase concluída', modo: 'maior', graus: [0, 3, 4, 0, 5, 3, 4, 0] },
];

const passos = (...on: number[]) => Array.from({ length: 16 }, (_, i) => on.includes(i));
export const BATIDAS: { nome: string; bateria: Record<Peca, boolean[]> }[] = [
  { nome: 'Pista', bateria: { bumbo: passos(0, 4, 8, 12), caixa: passos(), chimbal: passos(2, 6, 10, 14), palma: passos(4, 12) } },
  { nome: 'Galope', bateria: { bumbo: passos(0, 3, 4, 7, 8, 11, 12, 15), caixa: passos(4, 12), chimbal: passos(2, 6, 10, 14), palma: passos() } },
  { nome: 'Rock', bateria: { bumbo: passos(0, 6, 8), caixa: passos(4, 12), chimbal: passos(0, 2, 4, 6, 8, 10, 12, 14), palma: passos() } },
  { nome: 'Vazia', bateria: { bumbo: passos(), caixa: passos(), chimbal: passos(), palma: passos() } },
];

/** uma ideia de melodia sem IA: notas do acorde nos tempos fortes, passos vizinhos entre eles */
export function ideiaDeMelodia(acordes: number[]): Nota[] {
  const ritmos = [[0, 2, 4, 6], [0, 3, 6], [0, 2, 3, 4, 6], [0, 4, 6, 7], [0, 1, 2, 4, 6], [0, 6]];
  const notas: Nota[] = []; let g = 7 + [0, 2, 4][Math.floor(Math.random() * 3)];
  const motivo = ritmos[Math.floor(Math.random() * ritmos.length)];
  acordes.forEach((grau, c) => {
    const ritmo = c % 2 === 0 ? motivo : ritmos[Math.floor(Math.random() * ritmos.length)];
    const doAcorde = [0, 2, 4, 7, 9, 11, 14].map((i) => grau + i).filter((x) => x >= 4 && x <= 14);
    ritmo.forEach((p, i) => {
      if (i === 0 || p === 4) g = doAcorde.reduce((a, b) => (Math.abs(b - g) < Math.abs(a - g) ? b : a));   // tempo forte: nota do acorde mais perto
      else g = Math.max(3, Math.min(14, g + [-2, -1, -1, 1, 1, 2][Math.floor(Math.random() * 6)]));
      const prox = ritmo[i + 1] ?? 8;
      notas.push({ p: c * 8 + p, d: Math.min(prox - p, c === acordes.length - 1 && i === ritmo.length - 1 ? 8 - p : 3), g });
    });
  });
  return notas;
}

export function projetoNovo(kit: Kit = 'trance'): Projeto {
  const prog = PROGRESSOES[0];
  return {
    nome: 'Minha primeira música', bpm: kit === 'trance' ? 138 : kit === 'retro' ? 150 : 104, tom: 2, modo: prog.modo, kit,
    acordes: [...prog.graus], melodia: ideiaDeMelodia(prog.graus),
    bateria: structuredClone(BATIDAS[0].bateria), mudo: { melodia: false, acordes: false, baixo: false, bateria: false },
  };
}

const CHAVE = 'beatnator-projeto-1';
export function carregar(): Projeto {
  try { const s = localStorage.getItem(CHAVE); if (s) return { ...projetoNovo(), ...JSON.parse(s) }; } catch { /* projeto corrompido: começa do zero */ }
  return projetoNovo();
}
export const salvar = (p: Projeto) => localStorage.setItem(CHAVE, JSON.stringify(p));
