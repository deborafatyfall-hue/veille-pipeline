# Pipeline de veille & carrousels

Projet 1 du programme d'apprentissage (Python, SQL, Linux, Docker).

Objectif : collecter automatiquement des articles depuis des flux RSS/Atom,
les stocker dans une base SQL, puis générer des brouillons de contenu
(synthèses, trames de carrousels) au format Markdown.

## État d'avancement

- [x] **Jour 1** — Socle : dépôt Git, collecte des flux RSS/Atom et affichage des titres/liens.
- [ ] **Jour 2** — Base SQL : table `articles`, insertion sans doublons, requêtes de contrôle.
- [ ] **Jour 3** — Générateur de brouillon Markdown.
- [ ] **Jour 4** — Dockerisation (Dockerfile + `docker-compose.yml`).
- [ ] **Jour 5** — Automatisation (cron/systemd), logs, README et post-mortem.

## Prérequis

- WSL2 (Ubuntu) avec Python 3.10+ (`python3 --version`).
- Aucune dépendance externe pour le Jour 1 : uniquement la bibliothèque standard.

## Utilisation (Jour 1)

Depuis WSL, à la racine du projet :

```bash
python3 collect.py               # affiche jusqu'à 5 articles par source
python3 collect.py --limit 10    # affiche jusqu'à 10 articles par source
python3 collect.py --limit 0     # affiche le comptage sans les titres
```

### Configuration

Les flux sont listés dans `feeds.txt`, une URL par ligne.
Ajoute, retire ou commente des lignes (avec `#`) selon ta thématique.

### Format de sortie

```
[1/8] Lecture de https://www.lemondeinformatique.fr/...
    Le Monde Informatique : 20 articles (20 nouveaux)

=== Veille du 21/12/2026 21:30 ===

# Le Monde Informatique (20 articles)
  - Titre de l'article
    https://...
    publié : Mon, 21 Dec 2026 18:00:00 +0100

Total : 142 articles uniques sur 8 sources.
```

## Structure du projet

```
veille-pipeline/
├── collect.py      # script de collecte (Jour 1)
├── feeds.txt       # liste des flux suivis
├── .gitignore
├── README.md
└── POSTMORTEM.md   # journal des erreurs rencontrées (à compléter)
```

## Pistes pour la suite

- Jour 2 : table `articles (id, title, url UNIQUE, source, published_at, collected_at, used)` dans SQLite.
- Jour 3 : génération d'un brouillon Markdown à partir des articles non traités (`used = 0`).
- Jour 4 : Dockerfile + volume persistant pour la base et les brouillons.
- Jour 5 : exécution planifiée, logs, README final, post-mortem.
