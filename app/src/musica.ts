// Uma música é um dado com trilhas: cada trilha é um instrumento mais as notas dele (tempos em batidas/semínimas).
// Vem de uma partitura (MusicXML), de um MIDI, ou do que a pessoa criar. O modo banda é só ter várias trilhas.
import type { InstId } from './motor';

export type NotaT = { t: number; d: number; midi: number };
export type Trilha = { nome: string; instrumento: InstId; notas: NotaT[] };
/** compasso = batidas por compasso (padrão 4); anacruse = batidas antes do primeiro compasso inteiro */
export type Musica = { titulo: string; autor?: string; bpm: number; trilhas: Trilha[]; fim: number; compasso?: number; anacruse?: number };

export const CORES = ['#5fe0ff', '#ffc46b', '#b79cff', '#7dffa8', '#ff8fb8', '#ffe66b'];

const SEMITONS: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const fecha = (titulo: string, autor: string | undefined, bpm: number, trilhas: Trilha[]): Musica => {
  const vivas = trilhas.filter((t) => t.notas.length);
  for (const t of vivas) t.notas.sort((a, b) => a.t - b.t || a.midi - b.midi);
  return { titulo, autor, bpm, trilhas: vivas, fim: Math.max(0, ...vivas.flatMap((t) => t.notas.map((n) => n.t + n.d))) };
};

/** MusicXML (score-partwise, sem compactar) → Música. Lê altura, duração, acordes, ligaduras, vozes e o andamento. */
export function deMusicXML(texto: string, nomeArquivo = 'Partitura'): Musica {
  const doc = new DOMParser().parseFromString(texto, 'application/xml');
  if (doc.querySelector('parsererror') || !doc.querySelector('score-partwise')) throw new Error('Não consegui ler esse arquivo como MusicXML (score-partwise).');
  const nomes = new Map<string, string>();
  doc.querySelectorAll('part-list score-part').forEach((p) => nomes.set(p.getAttribute('id') ?? '', p.querySelector('part-name')?.textContent?.trim() ?? ''));
  let bpm = 0; const trilhas: Trilha[] = [];
  doc.querySelectorAll('score-partwise > part').forEach((parte, pi) => {
    const porPauta = new Map<string, NotaT[]>(); const abertas = new Map<string, NotaT>();
    let div = 1, t = 0, inicioAnterior = 0;
    for (const comp of parte.querySelectorAll(':scope > measure')) {
      for (const el of comp.children) {
        if (el.tagName === 'attributes') { const d = el.querySelector('divisions'); if (d) div = Number(d.textContent) || 1; }
        else if (el.tagName === 'direction' || el.tagName === 'sound') { const s = el.tagName === 'sound' ? el : el.querySelector('sound[tempo]'); const v = Number(s?.getAttribute('tempo')); if (v && !bpm) bpm = v; }
        else if (el.tagName === 'backup') t -= Number(el.querySelector('duration')?.textContent ?? 0) / div;
        else if (el.tagName === 'forward') t += Number(el.querySelector('duration')?.textContent ?? 0) / div;
        else if (el.tagName === 'note') {
          if (el.querySelector('grace')) continue;
          const d = Number(el.querySelector('duration')?.textContent ?? 0) / div, acorde = !!el.querySelector('chord');
          const ini = acorde ? inicioAnterior : t; if (!acorde) { inicioAnterior = t; t += d; }
          const altura = el.querySelector('pitch'); if (!altura) continue;                       // pausa
          const midi = 12 * (Number(altura.querySelector('octave')?.textContent) + 1) + SEMITONS[altura.querySelector('step')?.textContent ?? 'C'] + Number(altura.querySelector('alter')?.textContent ?? 0);
          const pauta = el.querySelector('staff')?.textContent ?? '1', chave = `${pauta}:${midi}`;
          const tipos = [...el.querySelectorAll('tie')].map((x) => x.getAttribute('type'));
          const aberta = abertas.get(chave);
          if (aberta && tipos.includes('stop')) { aberta.d = ini + d - aberta.t; if (!tipos.includes('start')) abertas.delete(chave); continue; }
          const n = { t: ini, d, midi }; if (!porPauta.has(pauta)) porPauta.set(pauta, []); porPauta.get(pauta)!.push(n);
          if (tipos.includes('start')) abertas.set(chave, n);
        }
      }
    }
    const base = nomes.get(parte.getAttribute('id') ?? '') || `Parte ${pi + 1}`;
    [...porPauta.entries()].sort().forEach(([pauta, notas]) => trilhas.push({ nome: porPauta.size > 1 ? `${base} (${pauta === '1' ? 'mão direita' : 'mão esquerda'})` : base, instrumento: 'piano', notas }));
  });
  if (!trilhas.some((t) => t.notas.length)) throw new Error('A partitura não tem nenhuma nota que eu consiga tocar.');
  const titulo = doc.querySelector('work-title')?.textContent?.trim() || doc.querySelector('movement-title')?.textContent?.trim() || nomeArquivo.replace(/\.[^.]+$/, '');
  return fecha(titulo, doc.querySelector('creator[type="composer"]')?.textContent?.trim() || undefined, bpm || 100, trilhas);
}

/** Arquivo MIDI padrão (.mid) → Música: uma trilha por canal de cada faixa (o canal 10, de percussão, fica de fora por enquanto) */
export function deMIDI(dados: ArrayBuffer, nomeArquivo = 'MIDI'): Musica {
  const v = new DataView(dados); let p = 0;
  const txt = (n: number) => { let s = ''; for (let i = 0; i < n; i++) s += String.fromCharCode(v.getUint8(p++)); return s; };
  const u32 = () => { const x = v.getUint32(p); p += 4; return x; }, u16 = () => { const x = v.getUint16(p); p += 2; return x; };
  const vlq = () => { let x = 0, b; do { b = v.getUint8(p++); x = (x << 7) | (b & 127); } while (b & 128); return x; };
  if (txt(4) !== 'MThd') throw new Error('Esse arquivo não é um MIDI.');
  u32(); u16(); const nFaixas = u16(), ppq = u16(); if (ppq & 0x8000) throw new Error('MIDI com tempo em quadros (SMPTE) ainda não é aceito.');
  let bpm = 0, compasso = 0; const trilhas: Trilha[] = [];
  for (let f = 0; f < nFaixas && p < v.byteLength; f++) {
    if (txt(4) !== 'MTrk') break;
    const fim = u32() + p; let tique = 0, status = 0, nome = ''; const canais = new Map<number, NotaT[]>(), abertas = new Map<number, NotaT>();
    while (p < fim) {
      tique += vlq(); let b = v.getUint8(p);
      if (b & 128) { status = b; p++; } b = status;
      if (b === 0xff) { const tipo = v.getUint8(p++), n = vlq(); if (tipo === 0x51 && !bpm) bpm = Math.round(60000000 / ((v.getUint8(p) << 16) | (v.getUint8(p + 1) << 8) | v.getUint8(p + 2))); if (tipo === 0x58 && !compasso) compasso = v.getUint8(p) * 4 / 2 ** v.getUint8(p + 1); if (tipo === 3) { const q = p; nome = txt(n); p = q; } p += n; }
      else if (b === 0xf0 || b === 0xf7) p += vlq();
      else {
        const tipo = b & 0xf0, canal = b & 15, a = v.getUint8(p++), c = tipo === 0xc0 || tipo === 0xd0 ? 0 : v.getUint8(p++), chave = canal * 128 + a;
        if (tipo === 0x90 && c > 0) { if (canal === 9) continue; const n = { t: tique / ppq, d: 0.25, midi: a }; if (!canais.has(canal)) canais.set(canal, []); canais.get(canal)!.push(n); abertas.set(chave, n); }
        else if (tipo === 0x80 || tipo === 0x90) { const n = abertas.get(chave); if (n) { n.d = Math.max(0.05, tique / ppq - n.t); abertas.delete(chave); } }
      }
    }
    p = fim;
    for (const [canal, notas] of canais) trilhas.push({ nome: nome || `Faixa ${f + 1}${canais.size > 1 ? `, canal ${canal + 1}` : ''}`, instrumento: 'piano', notas });
  }
  if (!trilhas.length) throw new Error('Esse MIDI não tem notas que eu consiga tocar.');
  return { ...fecha(nomeArquivo.replace(/\.[^.]+$/, ''), undefined, bpm || 120, trilhas), compasso: compasso || 4 };
}

export async function abrirArquivo(arq: File): Promise<Musica> {
  const nome = arq.name.toLowerCase();
  if (nome.endsWith('.mid') || nome.endsWith('.midi')) return deMIDI(await arq.arrayBuffer(), arq.name);
  if (nome.endsWith('.mxl')) throw new Error('Esse é um MusicXML compactado (.mxl). Por enquanto abro o .musicxml sem compactar: no programa de partitura, exporte como "MusicXML não compactado".');
  return deMusicXML(await arq.text(), arq.name);
}
