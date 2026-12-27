#!/usr/bin/env bash
set -euo pipefail

# Dossier du script : /app dans le conteneur, le dépôt sur l'hôte
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BASE_DIR"

mkdir -p logs data drafts
LOG_FILE="${LOG_FILE:-$BASE_DIR/logs/veille.log}"

COLLECT_LIMIT="${COLLECT_LIMIT:-0}"
DRAFTS_LIMIT="${DRAFTS_LIMIT:-5}"

log() {
  printf '[%s] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*" | tee -a "$LOG_FILE"
}

log "Début pipeline (COLLECT_LIMIT=${COLLECT_LIMIT}, DRAFTS_LIMIT=${DRAFTS_LIMIT})"

if ! python3 collect.py --limit "$COLLECT_LIMIT" 2>&1 | tee -a "$LOG_FILE"; then
  log "ERREUR : la collecte a échoué."
  exit 1
fi

if ! python3 drafts.py --limit "$DRAFTS_LIMIT" 2>&1 | tee -a "$LOG_FILE"; then
  log "ERREUR : la génération des brouillons a échoué."
  exit 1
fi

log "Fin pipeline OK"
