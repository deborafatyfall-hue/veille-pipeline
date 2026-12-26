#!/usr/bin/env bash
set -euo pipefail

mkdir -p /app/logs /app/data /app/drafts
LOG_FILE="/app/logs/veille.log"

COLLECT_LIMIT="${COLLECT_LIMIT:-0}"
DRAFTS_LIMIT="${DRAFTS_LIMIT:-5}"

log() {
  printf '[%s] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*" | tee -a "$LOG_FILE"
}

log "Début pipeline (COLLECT_LIMIT=${COLLECT_LIMIT}, DRAFTS_LIMIT=${DRAFTS_LIMIT})"
python3 collect.py --limit "$COLLECT_LIMIT" 2>&1 | tee -a "$LOG_FILE"
python3 drafts.py --limit "$DRAFTS_LIMIT" 2>&1 | tee -a "$LOG_FILE"
log "Fin pipeline OK"
