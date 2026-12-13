// Teoria musical mínima: notas, escalas e acordes. Tudo em números MIDI (60 = Dó central).
export type Modo = 'maior' | 'menor';
export const NOMES = ['Dó', 'Dó♯', 'Ré', 'Ré♯', 'Mi', 'Fá', 'Fá♯', 'Sol', 'Sol♯', 'Lá', 'Lá♯', 'Si'];
export const ESCALAS: Record<Modo, number[]> = { maior: [0, 2, 4, 5, 7, 9, 11], menor: [0, 2, 3, 5, 7, 8, 10] };
export const PRETA = [false, true, false, true, false, false, true, false, true, false, true, false];

export const nome = (midi: number) => NOMES[((midi % 12) + 12) % 12];
export const freq = (midi: number) => 440 * 2 ** ((midi - 69) / 12);

/** grau da escala (0 = a tônica; pode passar de 6, sobe de oitava) → MIDI */
export function notaDoGrau(tom: number, modo: Modo, grau: number, base = 60): number {
  const esc = ESCALAS[modo];
  return base + tom + esc[((grau % 7) + 7) % 7] + 12 * Math.floor(grau / 7);
}

/** o acorde de três notas (tríade) montado sobre um grau da escala: uma nota sim, uma não */
export function triade(tom: number, modo: Modo, grau: number, base = 48): number[] {
  return [0, 2, 4].map((i) => notaDoGrau(tom, modo, grau + i, base));
}

/** "Ré m", "Fá", "Mi dim": o nome do acorde, lido das distâncias entre as notas */
export function nomeDoAcorde(tom: number, modo: Modo, grau: number): string {
  const [a, b, c] = triade(tom, modo, grau);
  const terca = b - a, quinta = c - a;
  return nome(a) + (quinta === 6 ? ' dim' : terca === 3 ? ' m' : '');
}

/** a base do piano roll: a tônica mais perto do Dó central */
export const baseDoTom = (tom: number) => (tom <= 5 ? 60 : 48);
export const estaNaEscala = (midi: number, tom: number, modo: Modo) => ESCALAS[modo].includes((((midi - tom) % 12) + 12) % 12);

const FORMAS: [number[], string][] = [
  [[0, 4, 7], 'maior'], [[0, 3, 7], 'menor'], [[0, 3, 6], 'diminuto'], [[0, 4, 8], 'aumentado'],
  [[0, 4, 7, 10], 'com sétima'], [[0, 4, 7, 11], 'com sétima maior'], [[0, 3, 7, 10], 'menor com sétima'], [[0, 7], 'sem terça (só a quinta)'],
];
/** o nome do acorde que estas notas formam ("Dó maior"), ou null se não for um dos conhecidos */
export function acordeQueSoa(midis: number[]): string | null {
  const pcs = [...new Set(midis.map((m) => ((m % 12) + 12) % 12))];
  if (pcs.length < 2) return null;
  for (const raiz of pcs) {
    const rel = pcs.map((p) => (p - raiz + 12) % 12).sort((a, b) => a - b).join();
    const forma = FORMAS.find(([f]) => f.join() === rel);
    if (forma) return `${NOMES[raiz]} ${forma[1]}`;
  }
  return null;
}
