import react from '@vitejs/plugin-react';
import path from 'node:path';
import { defineConfig, type Plugin } from 'vite';
// @ts-expect-error módulo JS puro, sem tipos
import { criarApi } from './servidor/api.mjs';

const RAIZ = path.resolve(__dirname, '..');       // a pasta do Beatnator: motor/, musicas/, saida/

/** O Estúdio, em modo dev: lista as faixas do repositório e serve os áudios e as artes (só leitura, só essas pastas). */
const RAIZ_APP = __dirname;
/** O Estúdio, em modo dev: a mesma API do app de desktop (servidor/api.mjs). */
function estudio(): Plugin {
  const ambiente = () => ({ raiz: RAIZ, ia: process.env.BENJAMIM_TOKEN ? { url: process.env.BEATNATOR_IA_URL ?? 'http://127.0.0.1:7790', token: process.env.BENJAMIM_TOKEN, agentes: (process.env.BEATNATOR_AGENTES ?? '').split(',').filter(Boolean) } : null });
  return { name: 'beatnator-estudio', configureServer(server) { server.middlewares.use(criarApi({ raiz: RAIZ, app: RAIZ_APP, ambiente })); } };
}

export default defineConfig({ plugins: [react(), estudio()], server: { port: 5180, strictPort: true } });
