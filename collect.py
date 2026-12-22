"""Pipeline de veille — étape 1 : collecte des flux RSS et Atom.

Jour 1 : récupère les flux listés dans feeds.txt, extrait les articles
(titre, lien, source, date de publication) et les affiche dans le terminal.
Aucune dépendance externe : uniquement la bibliothèque standard Python.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import db

BASE_DIR = Path(__file__).resolve().parent
FEEDS_FILE = BASE_DIR / "feeds.txt"
USER_AGENT = "VeillePipeline/0.1 (projet d'apprentissage; RSS lecteur)"
TIMEOUT = 15


def load_feeds(path: Path) -> list[str]:
    """Lit les URLs de flux, une par ligne ; ignore les lignes vides et #."""
    feeds: list[str] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        feeds.append(line)
    return feeds


def local_name(tag: str) -> str:
    """Retire le namespace XML : '{http://www.w3.org/2005/Atom}entry' -> 'entry'."""
    return tag.rsplit("}", 1)[-1]


def child_text(element: ET.Element, *names: str) -> str:
    """Retourne le texte du premier enfant dont le nom local correspond."""
    for child in element:
        if local_name(child.tag) in names:
            text = "".join(child.itertext()).strip()
            if text:
                return text
    return ""


def atom_link(entry: ET.Element) -> str:
    """Dans Atom, le lien est dans attribut href d'une balise <link>."""
    for child in entry:
        if local_name(child.tag) != "link":
            continue
        rel = child.attrib.get("rel", "alternate")
        href = child.attrib.get("href", "").strip()
        if href and rel == "alternate":
            return href
    # Certains flux Atom n'ont pas de rel : on accepte le premier href venu.
    for child in entry:
        if local_name(child.tag) == "link" and child.attrib.get("href"):
            return child.attrib["href"].strip()
    return ""


def parse_feed(payload: bytes) -> tuple[str, list[dict[str, str]]]:
    """Parse un flux RSS 2.0 ou Atom et retourne (titre_du_flux, articles)."""
    root = ET.fromstring(payload)

    if local_name(root.tag) == "feed":
        channel_title = child_text(root, "title")
        articles = []
        for entry in root:
            if local_name(entry.tag) != "entry":
                continue
            link = atom_link(entry)
            title = child_text(entry, "title")
            if not title or not link:
                continue
            articles.append(
                {
                    "title": title,
                    "url": link,
                    "published_at": child_text(entry, "published", "updated"),
                }
            )
        return channel_title, articles

    if local_name(root.tag) == "rss":
        channel = root.find("channel")
        if channel is None:
            raise ET.ParseError("Flux RSS sans balise <channel>")
        channel_title = child_text(channel, "title")
        articles = []
        for item in channel:
            if local_name(item.tag) != "item":
                continue
            link = child_text(item, "link", "guid")
            title = child_text(item, "title")
            if not title or not link:
                continue
            articles.append(
                {
                    "title": title,
                    "url": link,
                    "published_at": child_text(item, "pubDate", "date", "published"),
                }
            )
        return channel_title, articles

    raise ET.ParseError(f"Format de flux non reconnu : <{local_name(root.tag)}>")


def fetch_feed(url: str) -> bytes:
    """Télécharge le contenu brut d'un flux avec un délai maximal."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read()


def collect(feeds: list[str]) -> list[dict[str, str]]:
    """Parcourt tous les flux et retourne les articles collectés."""
    all_articles: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    for index, url in enumerate(feeds, start=1):
        print(f"[{index}/{len(feeds)}] Lecture de {url}")
        try:
            payload = fetch_feed(url)
            feed_title, articles = parse_feed(payload)
        except (urllib.error.URLError, TimeoutError, OSError, ET.ParseError) as error:
            print(f"    ERREUR : {error}", file=sys.stderr)
            continue

        source = feed_title or url
        fresh = 0
        for article in articles:
            if article["url"] in seen_urls:
                continue
            seen_urls.add(article["url"])
            article["source"] = source
            all_articles.append(article)
            fresh += 1
        print(f"    {source} : {len(articles)} articles ({fresh} nouveaux)")

    return all_articles


def display(articles: list[dict[str, str]], limit: int) -> None:
    """Affiche les titres et liens, regroupés par source."""
    print(f"\n=== Veille du {datetime.now().strftime('%d/%m/%Y %H:%M')} ===")
    by_source: dict[str, list[dict[str, str]]] = {}
    for article in articles:
        by_source.setdefault(article["source"], []).append(article)

    for source, items in by_source.items():
        print(f"\n# {source} ({len(items)} articles)")
        for article in items[:limit]:
            print(f"  - {article['title']}")
            print(f"    {article['url']}")
            if article["published_at"]:
                print(f"    publié : {article['published_at']}")

    print(f"\nTotal : {len(articles)} articles uniques sur {len(by_source)} sources.")


def main() -> int:
    db.init_db()

    parser = argparse.ArgumentParser(description="Collecte les articles des flux RSS/Atom.")
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="nombre d'articles affichés par source (défaut : 5)",
    )
    parser.add_argument(
        "--feeds",
        type=Path,
        default=FEEDS_FILE,
        help="fichier listant les flux (défaut : feeds.txt)",
    )
    args = parser.parse_args()

    feeds = load_feeds(args.feeds)
    if not feeds:
        print(f"Aucun flux trouvé dans {args.feeds}", file=sys.stderr)
        return 1

    articles = collect(feeds)
    if not articles:
        print("Aucun article collecté : vérifie les URLs des flux.", file=sys.stderr)
        return 1

    inserted = db.save_articles(articles)
    ignored = len(articles) - inserted
    print(
        f"\nBase de données : {inserted} nouveaux articles enregistrés, "
        f"{ignored} ignorés (déjà en base)."
    )

    display(articles, max(args.limit, 0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
