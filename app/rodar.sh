#!/usr/bin/env bash
# Beatnator, modo dev: liga a ponte de IA (Benjamim, com os agentes que existirem nesta máquina) e o app.
# A IA trabalha na pasta do repositório, com o mesmo motor e a mesma memória das sessões de terminal.
# Uso: bash app/rodar.sh        (Benjamim em ~/Repositórios/Benjamim, ou aponte BENJAMIM_DIR)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$(dirname "$AQUI")"; BJ="${BENJAMIM_DIR:-$HOME/Repositórios/Benjamim}"
CASA="$HOME/.beatnator"; mkdir -p "$CASA"; PORTA=7790
AGENTES=(); JSON=()
if command -v claude >/dev/null; then AGENTES+=(claude); JSON+=('{"id":"claude","label":"Claude Code","kind":"acp","command":"npx","args":["-y","@agentclientprotocol/claude-agent-acp@0.113.0"]}'); fi
if command -v codex >/dev/null; then AGENTES+=(codex); JSON+=('{"id":"codex","label":"Codex","kind":"acp","command":"npx","args":["-y","@agentclientprotocol/codex-acp@2.12.1"]}'); fi
if [ -f "$BJ/packages/server/dist/cli.js" ] && [ ${#AGENTES[@]} -gt 0 ]; then
  printf '{"server":{"host":"127.0.0.1","port":%s,"allowedRoots":["%s"]},"agents":[%s]}\n' "$PORTA" "$RAIZ" "$(IFS=,; echo "${JSON[*]}")" > "$CASA/benjamim.json"
  export BENJAMIM_TOKEN="$(head -c 16 /dev/urandom | od -An -tx1 | tr -d ' \n')" BENJAMIM_HOME="$CASA/benjamim"
  export BEATNATOR_IA_URL="http://127.0.0.1:$PORTA" BEATNATOR_AGENTES="$(IFS=,; echo "${AGENTES[*]}")"
  node "$BJ/packages/server/dist/cli.js" dev --config "$CASA/benjamim.json" --port "$PORTA" > "$CASA/benjamim.log" 2>&1 &
  IA=$!; trap 'kill $IA 2>/dev/null || true' EXIT
  echo "IA ligada (${AGENTES[*]}) na porta $PORTA; registro em $CASA/benjamim.log"
else
  echo "Sem IA: não achei o Benjamim em $BJ ou nenhum agente (claude, codex) instalado. O app abre mesmo assim."
fi
cd "$AQUI" && pnpm dev
