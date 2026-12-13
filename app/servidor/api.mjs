// A API do Beatnator, usada pelo servidor de desenvolvimento (vite.config.ts) e pelo servidor do app de desktop
// (servidor.mjs): faixas do repositório, áudios e artes (só leitura, só essas pastas), a estante em SQLite e o ambiente da IA.
import fs from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';

/** raiz = pasta do Beatnator (motor/, musicas/, saida/); app = pasta app/; ambiente() = { raiz, ia } */
export function criarApi({ raiz: RAIZ, app: APP, ambiente }) {
  const rotas = []; const rota = (prefixo, f) => rotas.push([prefixo, f]);
  const faixas = () => {
    const saida = fs.existsSync(path.join(RAIZ, 'saida')) ? fs.readdirSync(path.join(RAIZ, 'saida')) : [];
    return fs.readdirSync(path.join(RAIZ, 'musicas'), { withFileTypes: true }).filter((d) => d.isDirectory()).flatMap((d) => {
      const pasta = path.join(RAIZ, 'musicas', d.name), le = (f) => { try { return fs.readFileSync(path.join(pasta, f), 'utf8'); } catch { return ''; } };
      const fazer = le('fazer.sh'), prefixo = /saida\/([\w-]+)-\$/.exec(fazer)?.[1];
      if (!prefixo) return [];
      const versoes = saida.map((f) => new RegExp(`^${prefixo}-(v\\d+)\\.mp3$`).exec(f)?.[1]).filter((v) => !!v).sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
      if (!versoes.length) return [];
      const capitulos = [...le('descricao-youtube.txt').matchAll(/^(\d+):(\d\d) (.+)$/gm)].map((m) => ({ t: Number(m[1]) * 60 + Number(m[2]), nome: m[3].trim() }));
      const mudou = Math.max(...versoes.map((v) => fs.statSync(path.join(RAIZ, 'saida', `${prefixo}-${v}.mp3`)).mtimeMs));
      return [{ id: d.name, titulo: /title="([^"]+)"/.exec(fazer)?.[1] ?? d.name, autor: /composer="([^"]+)"/.exec(fazer)?.[1] ?? '', prefixo, versoes, capitulos,
        arte: fs.existsSync(path.join(pasta, 'video/arte.webp')) ? `musicas/${d.name}/video/arte.webp` : null, mudou }];
    }).sort((a, b) => b.mudou - a.mudou);
  };
      rota('/api/faixas', (_req, res) => { res.setHeader('Content-Type', 'application/json'); res.end(JSON.stringify(faixas())); });
      rota('/api/ambiente', (_req, res) => { res.setHeader('Content-Type', 'application/json'); res.end(JSON.stringify(ambiente())); });
      // a estante: dados/estante.db (SQLite), semeada por `pnpm estante`. O Palco lê dela e guarda nela.
      const banco = () => { const arq = path.join(APP, 'dados/estante.db'); if (!fs.existsSync(arq)) throw new Error('a estante ainda não foi semeada: rode pnpm estante'); return new DatabaseSync(arq); };
      const CAMPOS = 'id, titulo, autor, nivel, origem, licenca, fonte, bpm, batidas, trilhas, estudio';
      rota('/api/partituras', (req, res) => {
        res.setHeader('Content-Type', 'application/json');
        const falha = (e) => { res.statusCode = 400; res.end(JSON.stringify({ erro: String(e.message) })); };
        if (req.method === 'POST') {            // {id} marca uma peça da estante como "no Estúdio"; {musica} guarda uma partitura da pessoa
          let corpo = ''; req.on('data', (c) => { corpo += c; if (corpo.length > 8e6) req.destroy(); });
          req.on('end', () => {
            try {
              const pedido = JSON.parse(corpo), db = banco();
              if (typeof pedido.id === 'string') { db.prepare('UPDATE partituras SET estudio = 1 WHERE id = ?').run(pedido.id); res.end(JSON.stringify({ id: pedido.id })); db.close(); return; }
              const m = pedido.musica; if (typeof m?.titulo !== 'string' || !Array.isArray(m.trilhas)) throw new Error('isso não é uma música');
              const id = 'minha-' + (m.titulo.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60) || 'partitura');
              db.prepare(`INSERT INTO partituras (id, titulo, autor, origem, bpm, batidas, trilhas, musica, estudio, ordem) VALUES (?,?,?,'minha',?,?,?,?,1,9000)
                ON CONFLICT(id) DO UPDATE SET titulo=excluded.titulo, autor=excluded.autor, bpm=excluded.bpm, batidas=excluded.batidas, trilhas=excluded.trilhas, musica=excluded.musica, estudio=1`)
                .run(id, m.titulo, m.autor ?? '', m.bpm, m.fim, JSON.stringify(m.trilhas.map((t) => ({ nome: t.nome, notas: t.notas.length }))), JSON.stringify(m));
              db.close(); res.end(JSON.stringify({ id }));
            } catch (e) { falha(e); }
          });
          return;
        }
        try { const db = banco(); const linhas = db.prepare(`SELECT ${CAMPOS} FROM partituras ORDER BY ordem, titulo`).all(); db.close(); res.end(JSON.stringify(linhas.map((l) => ({ ...l, trilhas: JSON.parse(String(l.trilhas)), estudio: !!l.estudio })))); }
        catch (e) { falha(e); }
      });
      rota('/api/partitura', (req, res) => {
        res.setHeader('Content-Type', 'application/json');
        try { const db = banco(); const l = db.prepare('SELECT musica FROM partituras WHERE id = ?').get(new URL(req.url ?? '', 'http://x').searchParams.get('id') ?? ''); db.close(); if (!l) { res.statusCode = 404; res.end('{}'); } else res.end(l.musica); }
        catch (e) { res.statusCode = 500; res.end(JSON.stringify({ erro: String(e.message) })); }
      });
      rota('/api/arquivo', (req, res) => {
        const c = new URL(req.url ?? '', 'http://x').searchParams.get('c') ?? '';
        if (!/^saida\/[\w.-]+\.mp3$/.test(c) && !/^musicas\/[\w-]+\/video\/arte\.webp$/.test(c)) { res.statusCode = 403; res.end('fora do estúdio'); return; }
        const arq = path.join(RAIZ, c); if (!fs.existsSync(arq)) { res.statusCode = 404; res.end(); return; }
        const tam = fs.statSync(arq).size, faixa = /bytes=(\d*)-(\d*)/.exec(req.headers.range ?? '');
        res.setHeader('Content-Type', c.endsWith('.mp3') ? 'audio/mpeg' : 'image/webp'); res.setHeader('Accept-Ranges', 'bytes');
        if (faixa) {
          const ini = faixa[1] ? Number(faixa[1]) : 0, fim = faixa[2] ? Math.min(Number(faixa[2]), tam - 1) : tam - 1;
          res.statusCode = 206; res.setHeader('Content-Range', `bytes ${ini}-${fim}/${tam}`); res.setHeader('Content-Length', fim - ini + 1); fs.createReadStream(arq, { start: ini, end: fim }).pipe(res);
        } else { res.setHeader('Content-Length', tam); fs.createReadStream(arq).pipe(res); }
      });
  return (req, res, next) => {
    const caminho = (req.url ?? '').split('?')[0];
    const r = rotas.find(([p]) => caminho === p || caminho.startsWith(p + '/'));
    if (r) r[1](req, res); else next();
  };
}
