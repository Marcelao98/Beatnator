// Peças de domínio público transcritas à mão, que o semeador (estante/semear.ts) grava no banco junto com as do Mutopia.
// Cada trilha é um texto de notas:
// "Dó4 em notação americana:duração em batidas" (padrão 1), "-" é pausa, "+" junta notas num acorde. Ex.: "C4 E4:.5 -:.5 C3+G3:2".
import type { Musica, NotaT, Trilha } from './musica.ts';

const SEMI: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const midiDe = (n: string) => { const m = /^([A-G])(#|b)?(\d)$/.exec(n); if (!m) throw new Error(`nota inválida na estante: ${n}`); return 12 * (Number(m[3]) + 1) + SEMI[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0); };
function notas(texto: string, inicio = 0): NotaT[] {
  const out: NotaT[] = []; let t = inicio;
  for (const tk of texto.split(/[\s|]+/).filter(Boolean)) {
    const [alt, dur] = tk.split(':'), d = dur ? Number(dur) : 1;
    if (alt !== '-') for (const n of alt.split('+')) out.push({ t, d, midi: midiDe(n) });
    t += d;
  }
  return out;
}
const rep = (s: string, n: number) => Array(n).fill(s).join(' ');
type Parte = [nome: string, texto: string, inicio?: number];
function peca(titulo: string, autor: string, bpm: number, compasso: number, partes: Parte[], anacruse = 0): Musica {
  const trilhas: Trilha[] = partes.map(([nome, texto, inicio]) => ({ nome, instrumento: 'piano', notas: notas(texto, inicio) }));
  return { titulo, autor, bpm, trilhas, compasso, anacruse, fim: Math.max(...trilhas.flatMap((t) => t.notas.map((n) => n.t + n.d))) };
}

const BRILHA_A = 'C4 C4 G4 G4 | A4 A4 G4:2 | F4 F4 E4 E4 | D4 D4 C4:2', BRILHA_B = 'G4 G4 F4 F4 | E4 E4 D4:2';
const BRILHA_EA = 'C3+G3:2 C3+G3:2 | F3+A3:2 C3+G3:2 | F3+A3:2 C3+G3:2 | G3+B3:2 C3+G3:2', BRILHA_EB = 'C3+G3:2 F3+A3:2 | C3+G3:2 G3+B3:2';
const JACQUES = 'C4 D4 E4 C4 | C4 D4 E4 C4 | E4 F4 G4:2 | E4 F4 G4:2 | G4:.5 A4:.5 G4:.5 F4:.5 E4 C4 | G4:.5 A4:.5 G4:.5 F4:.5 E4 C4 | C4 G3 C4:2 | C4 G3 C4:2';
const S = ':.25';
const ELISE_D = `E5${S} D#5${S} | E5${S} D#5${S} E5${S} B4${S} D5${S} C5${S} | A4:.5 -${S} C4${S} E4${S} A4${S} | B4:.5 -${S} E4${S} G#4${S} B4${S} | C5:.5 -${S} E4${S} E5${S} D#5${S} |`
  + ` E5${S} D#5${S} E5${S} B4${S} D5${S} C5${S} | A4:.5 -${S} C4${S} E4${S} A4${S} | B4:.5 -${S} E4${S} C5${S} B4${S} | A4:1`;
const LA = `A2${S} E3${S} A3${S} -:.75`, MI = `E2${S} E3${S} G#3${S} -:.75`;
const ELISE_E = `-:2 | ${LA} | ${MI} | ${LA} | -:1.5 | ${LA} | ${MI} | A2${S} E3${S} A3:.5`;
const ODE_A = 'E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4', ODE_D = `${ODE_A} | E4:1.5 D4:.5 D4:2 | ${ODE_A} | D4:1.5 C4:.5 C4:2 | D4 D4 E4 C4 | D4 E4:.5 F4:.5 E4 C4 | D4 E4:.5 F4:.5 E4 D4 | C4 D4 G3:2 | ${ODE_A} | D4:1.5 C4:.5 C4:2`;
const ODE_EA = 'C3+G3:4 | G2+G3:4 | C3+G3:4', ODE_E = `${ODE_EA} | G2+G3:4 | ${ODE_EA} | G2+G3:2 C3+G3:2 | G2+G3:4 | G2+G3:2 C3+G3:2 | G2+G3:2 C3+G3:2 | C3+G3:2 G2:2 | ${ODE_EA} | G2+G3:2 C3+G3:2`;
const CANON_BAIXO = 'D3:2 A2:2 B2:2 F#2:2 G2:2 D2:2 G2:2 A2:2';
const CANON_A = 'F#5:2 E5:2 D5:2 C#5:2 B4:2 A4:2 B4:2 C#5:2', CANON_B = 'D5:2 C#5:2 B4:2 A4:2 G4:2 F#4:2 G4:2 E4:2', CANON_C = 'D4 F#4 A4 G4 F#4 D4 F#4 E4 D4 B3 D4 A4 G4 B4 A4 G4';

export type NaEstante = { id: string; nivel: 'fácil' | 'médio' | 'difícil'; musica: Musica };
export const ESTANTE: NaEstante[] = [
  { id: 'brilha-brilha-estrelinha', nivel: 'fácil', musica: peca('Brilha, Brilha, Estrelinha', 'melodia francesa do séc. XVIII', 96, 4, [['Mão direita', `${BRILHA_A} | ${BRILHA_B} | ${BRILHA_B} | ${BRILHA_A}`], ['Mão esquerda', `${BRILHA_EA} | ${BRILHA_EB} | ${BRILHA_EB} | ${BRILHA_EA}`]]) },
  { id: 'frere-jacques', nivel: 'fácil', musica: peca('Frère Jacques (em cânone)', 'canção tradicional francesa', 108, 4, [['Primeira voz', `${JACQUES} | ${JACQUES}`], ['Segunda voz (entra depois)', JACQUES.replace(/([A-G])(\d)/g, (_, l, o) => `${l}${Number(o) - 1}`), 8]]) },
  { id: 'ode-a-alegria', nivel: 'fácil', musica: peca('Ode à Alegria', 'Ludwig van Beethoven', 108, 4, [['Mão direita', ODE_D], ['Mão esquerda', ODE_E]]) },
  { id: 'fur-elise-tema', nivel: 'fácil', musica: peca('Für Elise (só o tema)', 'Ludwig van Beethoven', 62, 1.5, [['Mão direita', ELISE_D], ['Mão esquerda', ELISE_E]], 0.5) },
  { id: 'pachelbel-canone', nivel: 'médio', musica: peca('Cânone em Ré (três vozes)', 'Johann Pachelbel', 92, 4, [['Violino 1', `${CANON_A} ${CANON_B} ${CANON_C} D4:4`, 16], ['Violino 2', `${CANON_A} ${CANON_B} F#4:4`, 32], ['Baixo', `${rep(CANON_BAIXO, 4)} D3:4`]]) },
];
