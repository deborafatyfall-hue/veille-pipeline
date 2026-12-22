# PROGRESS — Pipeline de veille & carrousels

> Dernière mise à jour : 22/12/2026 (fin du Jour 2)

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

### Jour 2 — Base SQLite & insertion sans doublons (terminé le 22/12/2026)

- [x] `db.py` créé : `get_connection()`, `init_db()`, `save_articles(articles)`
- [x] Base `data/veille.db` et table `articles` :
  `id`, `title`, `url UNIQUE`, `source`, `published_at`, `collected_at` (défaut `CURRENT_TIMESTAMP`), `used` (défaut `0`, `CHECK (used IN (0, 1))`)
- [x] `save_articles` :
  - requête paramétrée `INSERT OR IGNORE INTO articles (title, url, source, published_at) VALUES (?, ?, ?, ?)` ;
  - insertion en lot avec `conn.executemany` ;
  - `published_at` vide (`""`) converti en `None` ;
  - comptage des lignes réellement insérées via `conn.total_changes` avant / après ;
  - transaction `with conn:` (commit automatique, annulation en cas d'erreur) et fermeture dans `finally`.
- [x] Test unitaire de `save_articles` : `1` au 1er appel, `0` au 2e, une seule ligne en base (`used = 0`), puis base remise à zéro (`rm -f data/veille.db`)
- [x] `collect.py` branché sur SQLite :
  - `import db` en haut ;
  - `db.init_db()` au début de `main()` ;
  - après `articles = collect(feeds)` : `inserted = db.save_articles(articles)`, `ignored = len(articles) - inserted`, affichage `N nouveaux articles enregistrés, M ignorés (déjà en base)`.
- [x] Test d'idempotence réel (2 passages successifs de `python3 collect.py --limit 0`) :
  - 1er passage : **252 nouveaux articles enregistrés** ;
  - 2e passage : **0 nouveau, 252 ignorés** — le stock ne double pas.
- [x] Requêtes SQL de contrôle :
  - volume total : **252 articles** ;
  - volume par source : Korben 57, Next 50, Le Monde Informatique 50, Journal du Geek 30, Hacker News 20, Numerama 15, LinuxFr 15, ActuIA 15 ;
  - doublons d'URL : **aucun** ;
  - 5 derniers articles : bien présents avec titre et source.
- [x] `used = 0` pour les 252 articles : prêts à être traités au Jour 3.
- [ ] Commit et push du Jour 2 (`db.py` + `collect.py`) — **à faire** (état Git au 22/12 : `db.py` non suivi, `collect.py` modifié).

## En cours

- Aucun développement en cours : le Jour 2 est terminé côté code et tests.
- Reste la clôture Git du Jour 2 : `git add db.py collect.py`, commit et push.

## Prochaine étape

### Jour 3 — Générateur de brouillon Markdown

- [ ] Sélectionner les articles `used = 0` en base
- [ ] Générer une trame de carrousel Markdown (accroche, faits marquants, sources, question finale) dans `drafts/`
- [ ] Passer les articles utilisés à `used = 1` dans une même transaction

**Livrable attendu** : un ou plusieurs brouillons Markdown dans `drafts/`, et les articles traités marqués `used = 1` pour ne pas être régénérés.

## Décisions et blocages

### Décisions

- **Bibliothèque standard uniquement** pour les Jours 1 et 2 (`urllib`, `xml.etree.ElementTree`, `sqlite3`, `argparse`, `pathlib`) : aucune dépendance à installer, donc aucun blocage lié à l'absence de pip.
- **Flux par défaut** : tech / Linux / IA / numérique grand public en français + Hacker News. Liste facilement modifiable dans `feeds.txt` selon la niche éditoriale choisie.
- **Projet stocké dans le dossier de travail Windows** (`...\Projet par défaut\veille-pipeline`), exécuté depuis WSL via `/mnt/c/...` : suffisant pour un projet Python/SQLite léger et visible dans l'espace de travail OpenCode.
- **SQLite d'abord** (Jour 2), PostgreSQL éventuellement plus tard (Projet 2 / Docker).
- **Pas de React/JS dans le Projet 1** : le suivi du document Gemini n'en contient pas ; React/JS est prévu pour le Projet 3 (portfolio).
- **Idempotence en base** : `url UNIQUE` + `INSERT OR IGNORE` plutôt qu'une vérification manuelle avant insertion ; la base elle-même garantit l'absence de doublons.
- **Base non versionnée** : `data/veille.db` reste locale et est ignorée par Git (`*.db` dans `.gitignore`).
- **Méthode de travail** : spécifications, découpage et revue avec Gemini ; implémentation, tests et commandes dans WSL avec OpenCode.
- **Suivi du travail** : `PROGRESS.md` (ce fichier) + `README.md` + `POSTMORTEM.md` côté dépôt, et page Notion « Veille-pipeline » côté suivi global.

### Blocages

- **pip / venv absents dans WSL** (`No module named pip`) — non bloquant pour les Jours 1, 2 et 3 (stdlib). À installer seulement si un jour on a besoin de dépendances externes :
  `sudo apt update && sudo apt install -y python3-pip python3-venv`
- **Docker non installé dans WSL** (ni Docker Desktop) — nécessaire pour le **Jour 4**. Il faudra installer Docker Engine dans Ubuntu (commande `sudo`, mot de passe requis à ce moment-là).
- Aucun autre blocage rencontré.

### À noter

- La source LinuxFr remonte un nom avec une espace insécable avant les deux-points (`LinuxFr.org\xa0: les dépêches`) : sans impact sur le pipeline, à garder en tête pour d'éventuels traitements de texte.
