# POSTMORTEM — veille-pipeline

## Jour 1 — Dépendances Python
- **Problème** : `pip` absent dans l'environnement initial.
- **Résolution** : conception du pipeline en Python standard library uniquement (`urllib`, `xml.etree.ElementTree`, `sqlite3`).

## Jour 4 — Dockerisation & droits (`root`)
- **Problème** : démon Docker non installé au départ ; absence de `newgrp` sous WSL Ubuntu pour recharger le groupe `docker`.
- **Résolution** : installation de Docker Engine + Compose v2, redémarrage de la session WSL.
- **Problème** : sans directive `user:`, les brouillons et journaux créés via bind mounts appartenaient à `root:root`.
- **Résolution** : ajout de `user: "${UID:-1000}:${GID:-1000}"` dans `docker-compose.yml`.
- **Problème** : absence du dossier `logs/` côté hôte avant `docker compose up`, provoquant un `Permission denied` sur `/app/logs/veille.log` une fois le conteneur passé en `1000:1000`.
- **Résolution** : création préalable de `mkdir -p data drafts logs` sur l'hôte.

## Jour 5 — Portabilité, `cron` et `logrotate`
- **Problème** : chemins `/app/...` codés en dur dans la première version de `run_pipeline.sh` et absence de ligne `ERREUR` explicite en cas d'échec.
- **Résolution** : calcul de `BASE_DIR` depuis `BASH_SOURCE[0]`, `cd "$BASE_DIR"`, garde-fous `if ! ...` et messages d'erreur horodatés.
- **Problème** : doublon potentiel dans `logs/veille.log` si `cron` redirige `docker compose` vers le même fichier que `tee -a`, plus avertissement de permissions (`0755`) et directive `su` sur `/mnt/c` avec `logrotate`.
- **Résolution** : redirection `cron` vers `logs/cron.log` avec `-T`, `chmod 644` sur `/etc/logrotate.d/veille-pipeline`, conservation de `su hp_elitebookfdf hp_elitebookfdf` et `copytruncate`.
- **Note éditoriale / parsing** : vigilance sur les caractères spéciaux dans les flux (ex. espaces insécables sur certains flux comme LinuxFr) et transmission explicite de `COLLECT_LIMIT` / `DRAFTS_LIMIT`.
