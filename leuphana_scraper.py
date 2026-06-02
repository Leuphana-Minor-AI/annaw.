"""
leuphana_scraper.py
-------------------
Scrapes press releases (Pressemitteilungen) from the Leuphana University website.
Source: https://www.leuphana.de/universitaet/pressemitteilungen.html

Strategy:
  1. Load the listing page and find all links matching the
     /pressemitteilungen-ansicht/ URL pattern.
  2. Visit each article page and extract title, date, and body text.
  3. Save results as CSV and JSON.

Usage:
  pip install requests beautifulsoup4 pandas
  python3 leuphana_scraper.py
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
from datetime import datetime

# ── Configuration ──────────────────────────────────────────────────────────────

BASE_URL    = "https://www.leuphana.de"
LISTING_URL = "https://www.leuphana.de/universitaet/pressemitteilungen.html"
LINK_MARKER = "/pressemitteilungen-ansicht/"   # pattern all article URLs contain

MAX_ARTICLES   = 30    # how many articles to scrape (increase if you want more)
DELAY_SECONDS  = 1.5   # polite delay between requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; LeuphanaResearchScraper/1.0; "
        "educational use only)"
    )
}


# ── Step 1: Collect article URLs from the listing page ────────────────────────

def get_article_links(url: str) -> list[str]:
    """Return all unique article URLs found on the listing page."""
    print(f"  → Lade Übersichtsseite: {url}")
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"  [FEHLER] {e}")
        return []

    soup = BeautifulSoup(r.text, "html.parser")

    links = set()
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if LINK_MARKER in href:
            full = href if href.startswith("http") else BASE_URL + href
            links.add(full)

    print(f"  {len(links)} Artikel-Links gefunden.\n")
    return sorted(links)


# ── Step 2: Scrape each article page ──────────────────────────────────────────

def scrape_article(url: str) -> dict | None:
    """Fetch one article page and extract title, date, and teaser/body."""
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"    [FEHLER] {url} — {e}")
        return None

    soup = BeautifulSoup(r.text, "html.parser")

    # ── Title: largest heading on the page ──────────────────────────────────
    title = "N/A"
    for tag in ["h1", "h2"]:
        t = soup.find(tag)
        if t:
            title = t.get_text(strip=True)
            break

    # ── Date: look for a <time> element or text containing a year ───────────
    date = "N/A"
    time_tag = soup.find("time")
    if time_tag:
        date = time_tag.get("datetime") or time_tag.get_text(strip=True)
    else:
        # Try to extract date from the URL itself (format: /YYYY/MM/DD/)
        import re
        m = re.search(r"/(\d{4})/(\d{2})/(\d{2})/", url)
        if m:
            date = f"{m.group(3)}.{m.group(2)}.{m.group(1)}"  # DD.MM.YYYY

    # ── Teaser / body text: first substantial <p> inside main content ────────
    teaser = "N/A"
    # Try common TYPO3 content containers first
    for selector in ["main p", "article p", ".content p", "#main-content p", "p"]:
        paragraphs = soup.select(selector)
        for p in paragraphs:
            text = p.get_text(strip=True)
            if len(text) > 60:   # skip very short / nav paragraphs
                teaser = text[:300]  # cap at 300 chars
                break
        if teaser != "N/A":
            break

    return {"title": title, "date": date, "teaser": teaser, "url": url}


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Leuphana Pressemitteilungen Scraper")
    print(f"  Gestartet: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60 + "\n")

    # 1. Get article links
    links = get_article_links(LISTING_URL)

    if not links:
        print("[!] Keine Links gefunden. Möglicherweise lädt die Seite Inhalte")
        print("    per JavaScript nach. Versuch: Selenium verwenden.")
        return

    links = links[:MAX_ARTICLES]
    print(f"Scraping {len(links)} Artikel...\n")

    # 2. Scrape each article
    results = []
    for i, url in enumerate(links, 1):
        print(f"  [{i}/{len(links)}] {url.split('/')[-1][:60]}")
        article = scrape_article(url)
        if article:
            results.append(article)
        time.sleep(DELAY_SECONDS)

    if not results:
        print("\n[!] Keine Daten gesammelt.")
        return

    # 3. Save
    df = pd.DataFrame(results).drop_duplicates(subset=["url"]).reset_index(drop=True)
    print(f"\n✓ {len(df)} Artikel gesammelt.")

    df.to_csv("leuphana_news.csv", index=False, encoding="utf-8-sig")
    print("✓ CSV gespeichert:  leuphana_news.csv")

    with open("leuphana_news.json", "w", encoding="utf-8") as f:
        json.dump(df.to_dict(orient="records"), f, ensure_ascii=False, indent=2)
    print("✓ JSON gespeichert: leuphana_news.json")

    print("\n── Vorschau ───────────────────────────────────────────")
    print(df[["date", "title"]].to_string(index=False))
    print("\nFertig.")


if __name__ == "__main__":
    main()
