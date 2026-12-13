// Semeia o banco da estante (dados/estante.db): as peças transcritas à mão (src/estante.ts) e os clássicos de domínio
// público do Mutopia Project (estante/classicos.json), lidos do MIDI de cada um. Só troca as peças de origem
// 'estante' e 'mutopia'; o que a pessoa guardou (origem 'minha') e a marca "no Estúdio" ficam.
// Uso: pnpm estante        (baixa os MIDIs que ainda não estiverem em estante/midi/)
import fs from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { ESTANTE } from '../src/estante.ts';
import { deMIDI, type Musica } from '../src/musica.ts';

const AQUI = import.meta.dirname, CACHE = path.join(AQUI, 'midi');
fs.mkdirSync(CACHE, { recursive: true }); fs.mkdirSync(path.join(AQUI, '../dados'), { recursive: true });
const db = new DatabaseSync(path.join(AQUI, '../dados/estante.db'));
db.exec(`CREATE TABLE IF NOT EXISTS partituras (
  id TEXT PRIMARY KEY, titulo TEXT NOT NULL, autor TEXT NOT NULL DEFAULT '', nivel TEXT NOT NULL DEFAULT '',
  origem TEXT NOT NULL,          -- 'estante' (transcrita aqui), 'mutopia' (MIDI do Mutopia Project) ou 'minha' (guardada pela pessoa)
  licenca TEXT NOT NULL DEFAULT '', fonte TEXT NOT NULL DEFAULT '',
  bpm REAL NOT NULL, batidas REAL NOT NULL, trilhas TEXT NOT NULL,   -- resumo: [{nome, notas}]
  musica TEXT NOT NULL,          -- a Música inteira em JSON: {titulo, autor, bpm, compasso, anacruse, trilhas:[{nome, instrumento, notas:[{t, d, midi}]}], fim}
  estudio INTEGER NOT NULL DEFAULT 0, ordem INTEGER NOT NULL DEFAULT 0)`);
const grava = db.prepare(`INSERT INTO partituras (id, titulo, autor, nivel, origem, licenca, fonte, bpm, batidas, trilhas, musica, ordem) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
  ON CONFLICT(id) DO UPDATE SET titulo=excluded.titulo, autor=excluded.autor, nivel=excluded.nivel, origem=excluded.origem, licenca=excluded.licenca, fonte=excluded.fonte,
  bpm=excluded.bpm, batidas=excluded.batidas, trilhas=excluded.trilhas, musica=excluded.musica, ordem=excluded.ordem`);
const NIVEL: Record<string, number> = { 'fácil': 0, 'médio': 1, 'difícil': 2 };
let ordem = 0;
const guardar = (id: string, nivel: string, origem: string, licenca: string, fonte: string, m: Musica) => {
  const r3 = (x: number) => Math.round(x * 1000) / 1000;
  for (const t of m.trilhas) for (const n of t.notas) { n.t = r3(n.t); n.d = r3(n.d); }
  grava.run(id, m.titulo, m.autor ?? '', nivel, origem, licenca, fonte, m.bpm, r3(m.fim), JSON.stringify(m.trilhas.map((t) => ({ nome: t.nome, notas: t.notas.length }))), JSON.stringify(m), NIVEL[nivel] * 1000 + ordem++);
  console.log(`  ${id}: ${m.trilhas.length} trilhas, ${m.trilhas.reduce((s, t) => s + t.notas.length, 0)} notas, ${m.bpm} bpm, ${Math.round((m.fim / m.bpm) * 60)} s`);
};

console.log('transcritas à mão:');
for (const p of ESTANTE) guardar(p.id, p.nivel, 'estante', 'Domínio público (transcrição do Beatnator)', '', p.musica);

console.log('do Mutopia Project:');
type Classico = { id: string; titulo: string; autor: string; nivel: string; midi: string; fonte: string; licenca: string };
const media = (t: Musica['trilhas'][number]) => t.notas.reduce((s, n) => s + n.midi, 0) / t.notas.length;
for (const c of JSON.parse(fs.readFileSync(path.join(AQUI, 'classicos.json'), 'utf8')) as Classico[]) {
  const arq = path.join(CACHE, `${c.id}.mid`);
  try {
    if (!fs.existsSync(arq)) { const r = await fetch(c.midi); if (!r.ok) throw new Error(`HTTP ${r.status}`); fs.writeFileSync(arq, Buffer.from(await r.arrayBuffer())); await new Promise((ok) => setTimeout(ok, 400)); }
    const b = fs.readFileSync(arq), m = deMIDI(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer);
    m.titulo = c.titulo; m.autor = c.autor;
    const primeira = Math.min(...m.trilhas.map((t) => t.notas[0].t)), corte = Math.floor(primeira / (m.compasso ?? 4)) * (m.compasso ?? 4);   // tira compassos vazios do começo
    if (corte > 0) { for (const t of m.trilhas) for (const n of t.notas) n.t -= corte; m.fim -= corte; }
    m.trilhas.sort((x, y) => media(y) - media(x));
    if (m.trilhas.length === 2) { m.trilhas[0].nome = 'Mão direita'; m.trilhas[1].nome = 'Mão esquerda'; } else m.trilhas.forEach((t, i) => { t.nome = m.trilhas.length === 1 ? 'Piano' : `Voz ${i + 1}`; });
    guardar(c.id, c.nivel, 'mutopia', c.licenca, c.fonte, m);
  } catch (e) { console.log(`  ${c.id}: FALHOU (${(e as Error).message})`); }
}
console.log(`no banco: ${(db.prepare('SELECT count(*) n FROM partituras').get() as { n: number }).n} partituras`);
