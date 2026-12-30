#!/usr/bin/env bash
# Avvia il sito in locale (http://localhost:1313/) e l'editor (http://localhost:1313/admin/).
cd "$(dirname "$0")" || exit 1
command -v hugo >/dev/null || { echo "Hugo non trovato: vedi README.md, passo 1."; exit 1; }
if command -v npx >/dev/null; then
  npx --yes decap-server & CMS=$!
  trap 'kill $CMS 2>/dev/null' EXIT
else
  echo "Node.js non trovato: il sito si vede, ma l'editor /admin non potrà salvare (README.md, passo 1)."
fi
hugo server --disableFastRender
