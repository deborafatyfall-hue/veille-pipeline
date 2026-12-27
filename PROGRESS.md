# PROGRESS — Pipeline de veille & carrousels

> Dernière mise à jour : 24/12/2026 (fin du Jour 3 ; Jour 3 bis noté pour le 25/12)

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
- [x] Commit `9dc643e` — « Jour 2 : base SQLite et insertion sans doublons » — poussé sur GitHub (`main`)

### Jour 3 — Générateur de brouillons Markdown (terminé le 24/12/2026)

- [x] `db.py` complété :
  - `get_unused_articles(limit=None)` : `SELECT id, title, url, source, published_at FROM articles WHERE used = 0 ORDER BY id ASC` (+ `LIMIT ?` optionnel), lignes converties en dicts via `sqlite3.Row` ;
  - `mark_as_used(ids)` : `UPDATE articles SET used = 1 WHERE id IN (?, ?, ...)` avec un `?` par id (requête paramétrée), comptage via `conn.total_changes`, transaction `with conn:` et fermeture dans `finally`.
- [x] `drafts.py` créé :
  - `slugify(title, max_length=60)` : normalisation NFKD + ASCII, tirets, longueur limitée (repli `article`) ;
  - `build_draft(article)` : trame Markdown de carrousel en 5 slides (Accroche, Faits marquants, Pourquoi ça compte, Source, Question finale), titre, source, date et lien pré-remplis ;
  - `write_draft(article)` : crée `drafts/` au besoin et écrit `drafts/<id>-<slug>.md` en UTF-8 ;
  - `generate(limit=5)` : `db.init_db()` → lire les articles `used = 0` → écrire tous les fichiers → puis `db.mark_as_used(ids)` (si une écriture échoue, rien n'est marqué en base ; noms de fichiers déterministes) ;
  - `main()` avec `argparse` : `--limit` (défaut 5, `0` = tous les articles non utilisés).
- [x] Test réel : **6 brouillons générés** dans `drafts/` (articles ids 1 à 6) → base : **6 articles `used = 1`**, **246 restants `used = 0`**.
- [x] Vérification sur copie isolée (sans modifier la vraie base) :
  - `--limit 2` deux fois de suite : ids 7–8 puis 9–10 (jamais les mêmes), `used = 1` : 8 puis 10 ;
  - `--limit 0` : 242 brouillons restants générés, `used = 1` : 252, `used = 0` : 0 ;
  - `--limit 0` relancé : `0 brouillon(s) généré(s)` (idempotence) ;
  - 252 fichiers cohérents (5 slides chacun, un fichier par id `used = 1`).
- [x] Commits et push :
  - `2b614b9` — « Jour 3 : génération de brouillons Markdown et marquage used=1 » (`db.py`, `drafts.py`) ;
  - `25508c2` — « Jour 3 : exemples de brouillons générés » (les 6 premiers brouillons versionnés dans `drafts/`).

## En cours

- Aucun développement en cours : le Jour 3 est terminé côté code, tests et Git.
- `drafts/` : les 6 premiers brouillons sont versionnés comme exemples ; à trancher avant le Jour 5 si les brouillons suivants sont versionnés ou ignorés.
- **Prévu pour demain (25/12/2026)** : **Jour 3 bis — rendu visuel des brouillons** (les fichiers Markdown actuels sont du contenu, pas du design). OpenCode proposera l'idée, le format et les couleurs ; rien n'est encore codé.

## Prochaine étape

### Jour 3 bis — Rendu visuel des brouillons (prévu le 25/12/2026)

- [ ] Valider la proposition visuelle d'OpenCode : idée, format, palette de couleurs, style des slides
- [ ] Écrire `render.py` : transformer un brouillon Markdown en diaporama HTML autonome (5 slides, navigation clavier, CSS inline, 0 dépendance)
- [ ] Prévisualiser dans le navigateur ; export PDF (impression) ou capture PNG par slide
- [ ] Décider du contenu des slides : `<à compléter>` ou exemple pré-rempli pour la démo

**Livrable attendu** : au moins un brouillon (le n° 1) affiché en 5 slides visuelles dans le navigateur, ouvrable hors ligne.

### Jour 4 — Dockerisation (Dockerfile + Compose)

- [ ] Installer Docker Engine dans WSL Ubuntu (`sudo`, mot de passe requis) — `docker` est absent de WSL au 24/12
- [ ] Écrire un `Dockerfile` minimal (Python + code du pipeline)
- [ ] Écrire `docker-compose.yml` avec volumes persistants pour `data/` et `drafts/`
- [ ] Vérifier la persistance après destruction du conteneur : la base et les brouillons survivent

**Livrable attendu** : le pipeline tourne dans un conteneur Docker, et les données (`data/`, `drafts/`) restent présentes après `docker compose down` puis `up`.

## Décisions et blocages

### Décisions

- **Bibliothèque standard uniquement** pour les Jours 1 à 3 (`urllib`, `xml.etree.ElementTree`, `sqlite3`, `argparse`, `pathlib`, `unicodedata`, `re`) : aucune dépendance à installer, donc aucun blocage lié à l'absence de pip.
- **Flux par défaut** : tech / Linux / IA / numérique grand public en français + Hacker News. Liste facilement modifiable dans `feeds.txt` selon la niche éditoriale choisie.
- **Projet stocké dans le dossier de travail Windows** (`...\Projet par défaut\veille-pipeline`), exécuté depuis WSL via `/mnt/c/...` : suffisant pour un projet Python/SQLite léger et visible dans l'espace de travail OpenCode.
- **SQLite d'abord** (Jour 2), PostgreSQL éventuellement plus tard (Projet 2 / Docker).
- **Pas de React/JS dans le Projet 1** : le suivi du document Gemini n'en contient pas ; React/JS est prévu pour le Projet 3 (portfolio).
- **Idempotence en base** : `url UNIQUE` + `INSERT OR IGNORE` plutôt qu'une vérification manuelle avant insertion ; la base elle-même garantit l'absence de doublons.
- **Base non versionnée** : `data/veille.db` reste locale et est ignorée par Git (`*.db` dans `.gitignore`).
- **1 article = 1 brouillon** : `drafts/<id>-<slug>.md` (plutôt qu'un fichier unique par date) ; nom déterministe → relancer ne crée pas de doublon de fichier.
- **Ordre écriture puis marquage** : tous les fichiers sont écrits avant `mark_as_used` ; si une écriture échoue, aucun article n'est marqué en base.
- **Brouillons exemples versionnés** : les 6 premiers brouillons sont dans Git comme exemples montrables.
- **Visuel prévu (Jour 3 bis)** : les brouillons Markdown sont du contenu, pas du design ; le rendu visuel sera ajouté séparément via un diaporama HTML généré en Python (stdlib), sans outil externe ni dépendance.
- **Méthode de travail** : spécifications, découpage et revue avec Gemini ; implémentation, tests et commandes dans WSL avec OpenCode.
- **Suivi du travail** : `PROGRESS.md` (ce fichier) + `README.md` + `POSTMORTEM.md` côté dépôt, et page Notion « Veille-pipeline » côté suivi global.

### Blocages

- **pip / venv absents dans WSL** (`No module named pip`) — non bloquant pour les Jours 1 à 3 (stdlib). À installer seulement si un jour on a besoin de dépendances externes :
  `sudo apt update && sudo apt install -y python3-pip python3-venv`
- **Docker non installé dans WSL** (vérifié le 24/12 : `docker` introuvable) — nécessaire pour le **Jour 4**. Installer Docker Engine dans Ubuntu (commande `sudo`, mot de passe requis à ce moment-là).
- Aucun autre blocage rencontré.

### À noter

- La source LinuxFr remonte un nom avec une espace insécable avant les deux-points (`LinuxFr.org\xa0: les dépêches`) : sans impact sur le pipeline, à garder en tête pour d'éventuels traitements de texte.
- `published_at` est recopié au format brut du flux (ex. `Tue, 22 Dec 2026 11:44:32 GMT` pour RSS) : lisible, à reformater plus tard si besoin.
- Le titre de l'article est recopié tel quel dans le Markdown du brouillon (les caractères Markdown éventuels ne sont pas échappés).

## Jour 4 — Dockerisation du pipeline (26–27/12/2026) ✅
- Commit de référence : `6604af7` (`Dockerfile`, `docker-compose.yml` avec `user: "${UID:-1000}:${GID:-1000}"`, `run_pipeline.sh`, `.dockerignore`).
- Image `veille-pipeline:local` construite ; persistance validée après `docker compose down` et propriétaires `hp_elitebookfdf` vérifiés après création préalable des dossiers hôtes.

## Jour 5 — Automatisation, logs et clôture (27/12/2026) ✅
- `run_pipeline.sh` rendu portable (`BASE_DIR`, `cd`, messages `ERREUR`), mode exécutable enregistré via `git add --chmod=+x`, `drafts/*` ajouté à `.gitignore`.
- `cron` configuré (`0 0 * * * ... docker compose run --rm -T pipeline >> logs/cron.log 2>&1`) ; `logrotate.conf` installé dans `/etc/logrotate.d/veille-pipeline` (`644`).
- Exécution réelle validée (397 articles / 7 utilisés, sans doublon dans `logs/veille.log`) et rotation forcée vérifiée (`logs/veille.log.1.gz`).
- Documentation (`README.md`, `POSTMORTEM.md`, `PROGRESS.md`) mise à jour pour la clôture 5/5.
