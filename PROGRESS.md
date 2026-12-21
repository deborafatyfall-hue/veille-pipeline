# PROGRESS — Pipeline de veille & carrousels

> Dernière mise à jour : 21/12/2026 (fin du Jour 1)

## Objectif

Construire, en 5 jours à raison de 2 h/jour, un pipeline de veille qui :

1. collecte automatiquement des articles depuis des flux RSS/Atom ;
2. les stocke dans une base SQL sans doublons ;
3. génère des brouillons de carrousels au format Markdown prêts à retravailler ;
4. tourne de façon reproductible dans Docker, planifiée et documentée.

Terrain d'apprentissage : **Python (stdlib), SQL (SQLite), Linux (WSL2), Docker / Docker Compose, Git**.
Projet 1 du programme « Idées de projets techniques (Python, SQL, Linux, Docker) ».

## Ce qui est fait

### Jour 1 — Socle & collecte RSS/Atom (terminé le 21/12/2026)

- [x] Dépôt Git initialisé (`main`), `.gitignore` en place
- [x] `feeds.txt` : 8 flux RSS/Atom (Le Monde Informatique, Next, Korben, LinuxFr, Numerama, Journal du Geek, ActuIA, Hacker News)
- [x] `collect.py` en bibliothèque standard uniquement :
  - téléchargement avec `urllib.request` (timeout 15 s, User-Agent dédié) ;
  - parsing RSS 2.0 **et** Atom avec `xml.etree.ElementTree` ;
  - extraction de `title`, `url`, `source`, `published_at` ;
  - erreurs isolées par source (un flux cassé n'arrête pas le pipeline) ;
  - déduplication par URL et option `--limit` (défaut : 5 par source).
- [x] Test réel dans WSL : **8 flux lus, 252 articles uniques en ~5 s**
- [x] `README.md` (installation, usage, structure, pistes) et `POSTMORTEM.md` (première entrée)
- [x] Commit `cf4837f` — « Jour 1 : collecte RSS/Atom en Python (stdlib) »
- [x] Suivi Notion créé : page projet, 5 tâches liées, journal des séances (séance 1 terminée)

## En cours

- Aucun développement en cours : le Jour 1 est clôturé.
- **Jour 2 prêt à démarrer** (tâche Notion « À faire »).

## Prochaine étape

### Jour 2 — Base SQLite & insertion sans doublons

- [ ] Créer `data/veille.db` et la table `articles` :
  `id`, `title`, `url UNIQUE`, `source`, `published_at`, `collected_at`, `used`
- [ ] Brancher `collect.py` sur SQLite
- [ ] Insérer avec `INSERT OR IGNORE` (idempotence réelle en base)
- [ ] Écrire 2–3 requêtes de contrôle : volume total, volume par source, doublons

**Livrable attendu** : lancer la collecte deux fois de suite et vérifier que le nombre d'articles ne double pas.

## Décisions et blocages

### Décisions

- **Bibliothèque standard uniquement** pour le Jour 1 (`urllib`, `xml.etree.ElementTree`, `sqlite3`, `argparse`, `pathlib`) : aucune dépendance à installer, donc aucun blocage lié à l'absence de pip.
- **Flux par défaut** : tech / Linux / IA / numérique grand public en français + Hacker News. Liste facilement modifiable dans `feeds.txt` selon la niche éditoriale choisie.
- **Projet stocké dans le dossier de travail Windows** (`...\Projet par défaut\veille-pipeline`), exécuté depuis WSL via `/mnt/c/...` : suffisant pour un projet Python/SQLite léger et visible dans l'espace de travail OpenCode.
- **SQLite d'abord** (Jour 2), PostgreSQL éventuellement plus tard (Projet 2 / Docker).
- **Pas de React/JS dans le Projet 1** : le suivi du document Gemini n'en contient pas ; React/JS est prévu pour le Projet 3 (portfolio).
- **Suivi du travail** : `PROGRESS.md` (ce fichier) + `README.md` + `POSTMORTEM.md` côté dépôt, et page Notion « Veille-pipeline » côté suivi global.

### Blocages

- **pip / venv absents dans WSL** (`No module named pip`) — non bloquant pour le Jour 1 et le Jour 2 (stdlib). À installer si un jour on a besoin de dépendances externes :
  `sudo apt update && sudo apt install -y python3-pip python3-venv`
- **Docker non installé dans WSL** (ni Docker Desktop) — nécessaire pour le **Jour 4**. Il faudra installer Docker Engine dans Ubuntu (commande `sudo`, mot de passe requis à ce moment-là).
- Aucun autre blocage rencontré.
