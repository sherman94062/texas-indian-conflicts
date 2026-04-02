"""
Scrape Texas–Indian conflict data from Grokipedia.
Parses the main Texas–Indian wars page and linked battle pages
to extract structured conflict records.
"""

import re
import csv
import sys
import time
import json
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://grokipedia.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

# Battle/conflict pages linked from the main article
BATTLE_PAGES = [
    "/page/Battle_of_Plum_Creek",
    "/page/Red_River_War",
    "/page/Council_House_Fight",
    "/page/Battle_of_the_Neches",
    "/page/Battle_of_Pease_River",
    "/page/Battle_of_Adobe_Walls",
    "/page/Warren_Wagon_Train_Raid",
    "/page/Fort_Parker_Massacre",
    "/page/Battle_of_Bandera_Pass",
    "/page/Battle_of_Dove_Creek",
    "/page/Battle_of_Bird%27s_Creek",
    "/page/Battle_of_Walker%27s_Creek",
    "/page/Elm_Creek_Raid",
    "/page/Battle_of_Stone_Houses",
    "/page/Salt_Creek_Massacre",
    "/page/Battle_of_Palo_Duro_Canyon",
    "/page/Buffalo_Wallow_Fight",
    "/page/Lost_Valley_Fight",
    "/page/Second_Battle_of_Adobe_Walls",
    "/page/Antelope_Hills_Expedition",
]


def fetch_page(path):
    url = f"{BASE_URL}{path}" if path.startswith("/") else path
    resp = requests.get(url, headers=HEADERS, timeout=30)
    if resp.status_code != 200:
        print(f"  Warning: {url} returned {resp.status_code}")
        return None
    return BeautifulSoup(resp.text, "html.parser")


def extract_text(soup):
    """Get clean text from page body."""
    for tag in soup.find_all(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)


def extract_sections(text):
    """Split text into sections by headings."""
    lines = text.split("\n")
    sections = []
    current_title = ""
    current_body = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Detect section headings (short lines, often title-case, no periods)
        if (len(line) < 120 and
            not line.endswith(".") and
            not line.startswith("[") and
            not line.startswith("(") and
            any(c.isupper() for c in line) and
            not line.isdigit()):
            if current_title and current_body:
                sections.append((current_title, " ".join(current_body)))
            current_title = line
            current_body = []
        else:
            current_body.append(line)

    if current_title and current_body:
        sections.append((current_title, " ".join(current_body)))

    return sections


def extract_year(text):
    """Extract the most relevant year from text."""
    # Look for explicit years in range
    years = [int(y) for y in re.findall(r'\b(1[789]\d{2})\b', text) if 1700 <= int(y) <= 1900]
    if years:
        return years[0]
    return None


def extract_date(text):
    """Try to extract a specific date from text."""
    # Patterns like "August 12, 1840" or "March 16, 1758"
    m = re.search(r'(\w+ \d{1,2},?\s*\d{4})', text)
    if m:
        return m.group(1)
    # Pattern like "December 18, 1860"
    m = re.search(r'(\d{1,2} \w+ \d{4})', text)
    if m:
        return m.group(1)
    return None


def extract_tribes(text):
    """Extract tribe names from text."""
    tribe_patterns = [
        "Comanche", "Kiowa", "Apache", "Lipan Apache", "Mescalero Apache",
        "Tonkawa", "Karankawa", "Wichita", "Caddo", "Cherokee",
        "Kickapoo", "Arapaho", "Cheyenne", "Delaware", "Shawnee",
        "Waco", "Tawakoni", "Kichai", "Penateka", "Quahadi",
        "Nokoni", "Kotsoteka", "Yamparika", "Taovayas",
    ]
    found = []
    for tribe in tribe_patterns:
        if tribe.lower() in text.lower():
            if tribe not in found:
                found.append(tribe)
    return found


def extract_forces(text):
    """Determine US force type from text."""
    forces = []
    text_lower = text.lower()
    if "ranger" in text_lower or "texas ranger" in text_lower:
        forces.append("Texas Rangers")
    if "u.s. army" in text_lower or "army" in text_lower or "cavalry" in text_lower or "infantry" in text_lower:
        forces.append("Army")
    if "settler" in text_lower or "colonist" in text_lower or "citizen" in text_lower:
        forces.append("Settlers")
    if "militia" in text_lower or "volunteer" in text_lower:
        forces.append("Militia")
    if not forces:
        forces.append("Unknown")
    return forces


def extract_location(text):
    """Extract location/place from text."""
    # Look for "County, Texas" or "in X County"
    m = re.search(r'(\w[\w\s]*?)\s*County(?:,?\s*Texas)?', text)
    county = m.group(1).strip() if m else None

    # Look for "near X" or "at X" or "along X"
    m = re.search(r'(?:near|at|along|outside)\s+(?:present-day\s+)?([A-Z][\w\s,]+?)(?:\.|,|\s+in\s)', text)
    place = m.group(1).strip() if m else None

    return county, place


def extract_casualties(text):
    """Extract casualty numbers from text."""
    us_cas = None
    native_cas = None

    # Look for patterns like "killing X soldiers/settlers/Texans"
    for m in re.finditer(r'kill(?:ing|ed)\s+(?:an estimated\s+|approximately\s+)?(\d+)[\s\-]+(\w+)', text):
        num = int(m.group(1))
        who = m.group(2).lower()
        if any(w in who for w in ["soldier", "texan", "ranger", "settler", "american", "trooper", "defender"]):
            us_cas = num
        elif any(w in who for w in ["warrior", "indian", "comanche", "native", "kiowa", "apache"]):
            native_cas = num

    # Look for "X killed" patterns
    for m in re.finditer(r'(\d+)\s+(?:\w+\s+)?(?:were\s+)?killed', text):
        num = int(m.group(1))
        if us_cas is None:
            us_cas = num

    # Look for casualty counts like "casualties: X"
    for m in re.finditer(r'(\d+)\s*(?:to\s*\d+)?\s*casualties', text):
        num = int(m.group(1))
        if us_cas is None:
            us_cas = num

    return us_cas, native_cas


def extract_outcome(text):
    """Determine battle outcome from text."""
    text_lower = text.lower()
    us_win_signals = ["decisive victory", "texan victory", "american victory", "us victory",
                      "dispersed", "routed", "destroyed the village", "overran the camp",
                      "defeated the", "drove the", "subdued"]
    native_win_signals = ["indian victory", "native victory", "comanche victory",
                          "repelled", "forced to retreat", "abandoned the"]
    inconclusive_signals = ["inconclusive", "indecisive", "withdrew", "both sides"]

    for s in us_win_signals:
        if s in text_lower:
            return "US Victory"
    for s in native_win_signals:
        if s in text_lower:
            return "Native Victory"
    for s in inconclusive_signals:
        if s in text_lower:
            return "Inconclusive"
    return "Unknown"


def parse_battle_page(path):
    """Parse a dedicated battle page for detailed info."""
    print(f"  Fetching {path}...")
    soup = fetch_page(path)
    if not soup:
        return None

    text = extract_text(soup)
    title = path.split("/page/")[-1].replace("_", " ").replace("%27", "'").replace("%E2%80%93", "–")

    date_text = extract_date(text[:1000])
    year = extract_year(text[:1000])
    tribes = extract_tribes(text)
    forces = extract_forces(text)
    county, place = extract_location(text[:2000])
    us_cas, native_cas = extract_casualties(text)
    outcome = extract_outcome(text)
    # Get first substantial paragraph as description
    desc_lines = [l for l in text.split("\n") if len(l) > 100]
    description = desc_lines[0][:500] if desc_lines else ""

    return {
        "name": title,
        "date_text": date_text or "",
        "year": year,
        "location": place or "",
        "county": county or "",
        "tribes": "; ".join(tribes),
        "us_force_type": "; ".join(forces),
        "us_casualties": us_cas,
        "native_casualties": native_cas,
        "outcome": outcome,
        "description": description,
        "source_url": f"{BASE_URL}{path}",
    }


def parse_main_page_conflicts(html_path):
    """Parse the main Texas–Indian wars page for conflict records."""
    with open(html_path, "r") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    text = extract_text(soup)
    sections = extract_sections(text)

    conflicts = []
    # Keywords that indicate a conflict section
    conflict_keywords = [
        "battle", "fight", "raid", "massacre", "expedition", "war",
        "engagement", "siege", "attack", "skirmish", "campaign",
        "capture", "assault", "conflict"
    ]

    for title, body in sections:
        title_lower = title.lower()
        if not any(kw in title_lower for kw in conflict_keywords):
            continue
        if len(body) < 100:
            continue

        date_text = extract_date(body[:500])
        year = extract_year(body[:500])
        if not year:
            year = extract_year(title)
        tribes = extract_tribes(body)
        forces = extract_forces(body)
        county, place = extract_location(body[:1000])
        us_cas, native_cas = extract_casualties(body)
        outcome = extract_outcome(body)

        conflicts.append({
            "name": title.replace("[edit]", "").strip(),
            "date_text": date_text or "",
            "year": year,
            "location": place or "",
            "county": county or "",
            "tribes": "; ".join(tribes),
            "us_force_type": "; ".join(forces),
            "us_casualties": us_cas,
            "native_casualties": native_cas,
            "outcome": outcome,
            "description": body[:500],
            "source_url": f"{BASE_URL}/page/Texas%E2%80%93Indian_wars",
        })

    return conflicts


def main():
    html_path = "/Users/arthursherman/AI_texas_history_researcher/scraper/grokipedia_raw.html"

    print("=== Parsing main page ===")
    main_conflicts = parse_main_page_conflicts(html_path)
    print(f"  Found {len(main_conflicts)} conflict sections on main page")

    print("\n=== Fetching individual battle pages ===")
    battle_conflicts = []
    for path in BATTLE_PAGES:
        result = parse_battle_page(path)
        if result:
            battle_conflicts.append(result)
        time.sleep(1)

    # Merge: battle pages take priority, add main page conflicts that aren't duplicates
    all_conflicts = list(battle_conflicts)
    battle_names = {c["name"].lower() for c in battle_conflicts}
    for c in main_conflicts:
        if c["name"].lower() not in battle_names:
            all_conflicts.append(c)

    print(f"\n=== Total unique conflicts: {len(all_conflicts)} ===")

    # Save as JSON for further processing
    out_json = "/Users/arthursherman/AI_texas_history_researcher/scraper/grokipedia_conflicts.json"
    with open(out_json, "w") as f:
        json.dump(all_conflicts, f, indent=2, default=str)
    print(f"Saved to {out_json}")

    # Also save as CSV
    out_csv = "/Users/arthursherman/AI_texas_history_researcher/scraper/grokipedia_conflicts.csv"
    fieldnames = ["name", "date_text", "year", "location", "county", "tribes",
                  "us_force_type", "us_casualties", "native_casualties", "outcome",
                  "description", "source_url"]
    with open(out_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_conflicts)
    print(f"Saved to {out_csv}")


if __name__ == "__main__":
    main()
