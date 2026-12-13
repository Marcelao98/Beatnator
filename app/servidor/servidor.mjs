// O servidor do app de desktop: serve a tela já compilada (dist/), a API (api.mjs) e liga a ponte de IA (Benjamim).
// Quem o inicia é o app Tauri (src-tauri), mas roda sozinho também: node servidor/servidor.mjs  → http://127.0.0.1:5190
import { spawn } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { criarApi } from './api.mjs';

const AQUI = import.meta.dirname, APP = path.resolve(AQUI, '..'), RAIZ = path.resolve(process.env.BEATNATOR_RAIZ ?? path.join(APP, '..'));
const PORTA = Number(process.env.BEATNATOR_PORTA ?? 5190), PORTA_IA = Number(process.env.BEATNATOR_PORTA_IA ?? 7791);
const DIST = path.join(APP, 'dist'), CASA = path.join(os.homedir(), '.beatnator');
fs.mkdirSync(CASA, { recursive: true });

// ---------------------------------------------------------------- a ponte de IA
const tem = (exe) => (process.env.PATH ?? '').split(':').some((d) => d && fs.existsSync(path.join(d, exe)));
let ia = null, benjamim = null;
const agentes = [];
if (tem('npx') && tem('claude')) agentes.push({ id: 'claude', label: 'Claude Code', kind: 'acp', command: 'npx', args: ['-y', '@agentclientprotocol/claude-agent-acp@0.113.0'] });
if (tem('npx') && tem('codex')) agentes.push({ id: 'codex', label: 'Codex', kind: 'acp', command: 'npx', args: ['-y', '@agentclientprotocol/codex-acp@2.12.1'] });
if (agentes.length && fs.existsSync(path.join(AQUI, 'benjamim.mjs'))) {
  const config = path.join(CASA, 'benjamim-app.json'), token = crypto.randomBytes(24).toString('hex');
  fs.writeFileSync(config, JSON.stringify({ server: { host: '127.0.0.1', port: PORTA_IA, allowedRoots: [RAIZ], allowedOrigins: ['http://localhost:*', 'http://127.0.0.1:*'] }, agents: agentes }, null, 1));
  const log = fs.openSync(path.join(CASA, 'benjamim-app.log'), 'w');
  benjamim = spawn(process.execPath, [path.join(AQUI, 'benjamim.mjs'), 'dev', '--config', config, '--port', String(PORTA_IA)],
    { env: { ...process.env, BENJAMIM_TOKEN: token, BENJAMIM_HOME: path.join(CASA, 'benjamim') }, stdio: ['ignore', log, log] });
  benjamim.on('exit', () => { ia = null; });
  ia = { url: `http://127.0.0.1:${PORTA_IA}`, token, agentes: agentes.map((a) => a.id) };
}

// ---------------------------------------------------------------- a tela e a API
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml',
  '.mp3': 'audio/mpeg', '.woff2': 'font/woff2', '.woff': 'font/woff', '.musicxml': 'application/xml', '.ico': 'image/x-icon' };
const api = criarApi({ raiz: RAIZ, app: APP, ambiente: () => ({ raiz: RAIZ, ia }) });
const servidor = http.createServer((req, res) => api(req, res, () => {
  let rel = decodeURIComponent((req.url ?? '/').split('?')[0]); if (rel.endsWith('/')) rel += 'index.html';
  let arq = path.join(DIST, rel);
  if (!arq.startsWith(DIST + path.sep) || !fs.existsSync(arq) || !fs.statSync(arq).isFile()) arq = path.join(DIST, 'index.html');
  if (!fs.existsSync(arq)) { res.statusCode = 500; res.end('A tela ainda não foi compilada: rode pnpm build na pasta app.'); return; }
  res.setHeader('Content-Type', TIPOS[path.extname(arq)] ?? 'application/octet-stream'); res.setHeader('Content-Length', fs.statSync(arq).size);
  if (arq.endsWith('index.html')) res.setHeader('Cache-Control', 'no-store');
  fs.createReadStream(arq).pipe(res);
}));
servidor.on('error', (e) => { console.error(`não consegui abrir a porta ${PORTA}: ${e.message}`); sair(1); });
servidor.listen(PORTA, '127.0.0.1', () => console.log(`Beatnator em http://127.0.0.1:${PORTA}${ia ? ` (IA: ${ia.agentes.join(', ')})` : ' (sem IA)'}`));

// ---------------------------------------------------------------- sair limpo, e não ficar órfão se o app morrer
function sair(codigo = 0) { try { benjamim?.kill('SIGTERM'); } catch { /* já foi */ } process.exit(codigo); }
process.on('SIGTERM', () => sair()); process.on('SIGINT', () => sair());
const pai = process.ppid; setInterval(() => { if (process.ppid !== pai) sair(); }, 2000).unref?.();
