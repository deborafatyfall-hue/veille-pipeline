# veille-pipeline

Pipeline automatisé de veille tech en Python (stdlib uniquement) : collecte de flux RSS/Atom, déduplication dans SQLite, génération de brouillons d'articles Markdown, exécution conteneurisée avec Docker Compose, planification via cron et rotation des journaux avec logrotate.

**Statut : 5/5 ✅** (Jours 1 à 5 terminés)

## Prérequis
- Exécution locale : Python 3.12+ (testé avec Python 3.14), accès réseau aux flux listés dans `feeds.txt`.
- Exécution conteneurisée / automatisée : WSL Ubuntu, Docker Engine (29.x), Docker Compose v2 (2.40+), cron, logrotate.

## Usage local
    python3 collect.py --limit 0
    python3 drafts.py --limit 5
    DRAFTS_LIMIT=1 ./run_pipeline.sh

## Usage avec Docker Compose
Créer les dossiers hôtes avant le premier lancement (sinon le démon Docker risque de créer les dossiers manquants en root:root via les bind mounts) :
    mkdir -p data drafts logs
    docker compose build
    COLLECT_LIMIT=0 DRAFTS_LIMIT=1 docker compose run --rm pipeline

Les données (`data/veille.db`), les brouillons (`drafts/`) et le journal (`logs/veille.log`) persistent sur l'hôte avec l'UID/GID utilisateur (`user: "${UID:-1000}:${GID:-1000}"`).

## Automatisation (cron) et rotation (logrotate)
- Cron (quotidien à minuit, fuseau Europe/Paris) :
      0 0 * * * cd "/mnt/c/Users/hp elitebook/Documents/Projet par défaut/veille-pipeline" && COLLECT_LIMIT=0 DRAFTS_LIMIT=5 docker compose run --rm -T pipeline >> logs/cron.log 2>&1
- Logrotate : configuration dans `logrotate.conf`, copiée vers `/etc/logrotate.d/veille-pipeline` (mode 644, weekly, rotate 4, compress, copytruncate, su hp_elitebookfdf hp_elitebookfdf).

## Structure du dépôt
- `collect.py` : lecture des flux RSS/Atom (`feeds.txt`) et insertion dédupliquée dans SQLite.
- `db.py` : couche d'accès SQLite (`data/veille.db`, suivi `used`).
- `drafts.py` : génération des brouillons Markdown dans `drafts/`.
- `feeds.txt` : liste des 8 sources surveillées.
- `run_pipeline.sh` : orchestrateur portable (`BASE_DIR` via `BASH_SOURCE[0]`, `set -euo pipefail`, messages `ERREUR`).
- `Dockerfile`, `docker-compose.yml`, `.dockerignore` : build et exécution du service `pipeline`.
- `logrotate.conf` : modèle de rotation pour `logs/veille.log`.
- `PROGRESS.md`, `POSTMORTEM.md` : journal d'avancement et retours d'expérience.

## Résultats & limites
- Dernière validation : 8 sources, 397 articles en base (7 marqués `used`), 7 brouillons, rotation forcée `veille.log.1.gz` vérifiée.
- Limites : sous WSL, cron ne s'exécute que lorsque l'environnement WSL est actif ; `logs/cron.log` n'est pas encore inclus dans `logrotate.conf` (optionnel) ; les fichiers sur `/mnt/c` passent par DrvFs.
