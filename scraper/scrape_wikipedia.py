"""
Scrape Texas–Indian conflict data from Wikipedia.
Targets multiple Wikipedia pages with structured tables about
frontier conflicts in Texas (1820–1890).
"""

import re
import csv
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "TexasConflictsResearch/1.0 (academic project)"}

WIKI_PAGES = [
    "https://en.wikipedia.org/wiki/Texas%E2%80%93Indian_wars",
    "https://en.wikipedia.org/wiki/List_of_battles_fought_in_Texas",
    "https://en.wikipedia.org/wiki/Red_River_War",
    "https://en.wikipedia.org/wiki/Comanche%E2%80%93Mexico_wars",
]


def fetch_page(url):
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")


def extract_tables(soup):
    """Extract all wikitables from a page."""
    rows = []
    for table in soup.find_all("table", class_="wikitable"):
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        if not headers:
            continue
        for tr in table.find_all("tr")[1:]:
            cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
            if cells:
                rows.append(dict(zip(headers, cells)))
    return rows


def extract_conflict_sections(soup):
    """Extract conflict info from prose sections with headings."""
    conflicts = []
    for heading in soup.find_all(["h2", "h3"]):
        title = heading.get_text(strip=True)
        # Skip non-conflict sections
        if any(skip in title.lower() for skip in [
            "see also", "references", "external", "notes", "further",
            "bibliography", "contents", "edit"
        ]):
            continue
        # Gather paragraph text after heading
        desc_parts = []
        sibling = heading.find_next_sibling()
        while sibling and sibling.name not in ["h2", "h3"]:
            if sibling.name == "p":
                desc_parts.append(sibling.get_text(strip=True))
            sibling = sibling.find_next_sibling()
        description = " ".join(desc_parts)
        if description and len(description) > 50:
            conflicts.append({
                "section_title": title.replace("[edit]", "").strip(),
                "description": description[:2000]
            })
    return conflicts


def scrape_all_pages():
    all_table_rows = []
    all_sections = []
    for url in WIKI_PAGES:
        try:
            print(f"Scraping {url}...")
            soup = fetch_page(url)
            all_table_rows.extend(extract_tables(soup))
            all_sections.extend(extract_conflict_sections(soup))
            time.sleep(1)  # Be respectful
        except Exception as e:
            print(f"  Error scraping {url}: {e}")
    return all_table_rows, all_sections


if __name__ == "__main__":
    table_rows, sections = scrape_all_pages()
    print(f"\nExtracted {len(table_rows)} table rows and {len(sections)} sections")

    # Save table rows
    if table_rows:
        keys = set()
        for r in table_rows:
            keys.update(r.keys())
        with open("wiki_table_rows.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=sorted(keys))
            writer.writeheader()
            writer.writerows(table_rows)

    # Save sections
    if sections:
        with open("wiki_sections.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["section_title", "description"])
            writer.writeheader()
            writer.writerows(sections)

    print("Saved to wiki_table_rows.csv and wiki_sections.csv")
