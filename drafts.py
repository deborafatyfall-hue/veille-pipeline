import argparse
import re
import unicodedata
from pathlib import Path

import db

BASE_DIR = Path(__file__).resolve().parent
DRAFTS_DIR = BASE_DIR / "drafts"


def slugify(title: str, max_length: int = 60) -> str:
    normalized = unicodedata.normalize("NFKD", title or "")
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_text.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug[:max_length].strip("-") or "article"


def build_draft(article: dict) -> str:
    title = (article.get("title") or "Sans titre").strip()
    source = (article.get("source") or "Source inconnue").strip()
    published_at = (article.get("published_at") or "non précisée").strip()
    url = (article.get("url") or "").strip()

    return f"""# {title}

> Source : {source} · Publié le : {published_at} · Lien : {url}

## Slide 1 — Accroche
<à compléter : une phrase qui interpelle>

## Slide 2 — Faits marquants
- <à compléter : point clé 1>
- <à compléter : point clé 2>
- <à compléter : point clé 3>

## Slide 3 — Pourquoi ça compte
<à compléter : enjeu / conséquence>

## Slide 4 — Source
- {source} — {url}

## Slide 5 — Question finale
<à compléter : question pour lancer la discussion>
"""


def write_draft(article: dict) -> Path:
    DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    slug = slugify(article.get("title", ""))
    filename = f"{article['id']}-{slug}.md"
    path = DRAFTS_DIR / filename
    path.write_text(build_draft(article), encoding="utf-8")
    return path


def generate(limit: int | None = 5) -> list[Path]:
    db.init_db()
    effective_limit = None if limit == 0 else limit
    articles = db.get_unused_articles(limit=effective_limit)
    if not articles:
        return []

    written_paths = [write_draft(article) for article in articles]
    ids = [article["id"] for article in articles]
    db.mark_as_used(ids)
    return written_paths


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Génère des brouillons de carrousels Markdown depuis SQLite."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Nombre d'articles à traiter (0 = tous les articles non utilisés, défaut : 5).",
    )
    args = parser.parse_args()

    paths = generate(limit=args.limit)
    print(f"{len(paths)} brouillon(s) généré(s) dans {DRAFTS_DIR.name}/.")
    for path in paths:
        print(f" - {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
