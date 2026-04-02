"""
Add new conflicts and fix existing records in the seed CSV.
Run after build_seed_csv.py to patch data.
"""

import csv
import time
import os
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

SEED_PATH = "/Users/arthursherman/AI_texas_history_researcher/texas_conflicts_dbt/seeds/texas_conflicts_raw.csv"

# Corrections to existing records
FIXES = {
    "Webster Massacre": {
        "date_text": "1839",
        "year": 1839,
        "location": "Brushy Creek, near Leander, Williamson County",
        "county": "Williamson",
        "tribes": "Comanche",
        "us_force_type": "Settlers",
        "outcome": "Native Victory",
        "description": "John Webster led a party of thirteen settlers attempting to establish a settlement. They were overtaken by a large Comanche war party near the headwaters of Brushy Creek and formed defenses with their wagons. All men were killed. Mrs. Webster and her two children were captured; they were later recovered. A monument was placed 1.5 miles east of Leander in 1936.",
        "source_url": "https://www.tshaonline.org/handbook/entries/webster-massacre",
    },
}

# New conflicts to add
NEW_CONFLICTS = [
    # Austin/Williamson County area conflicts
    {"name": "Brushy Creek Indian Fight", "date_text": "1838", "year": 1838, "location": "Brushy Creek, Williamson County", "county": "Williamson", "tribes": "Comanche", "us_force_type": "Settlers; Militia", "outcome": "Inconclusive", "description": "Settlers and militia skirmished with Comanche raiders along Brushy Creek in the area that would become Williamson County."},
    {"name": "Kenney's Fort Blockhouse Defense", "date_text": "1839", "year": 1839, "location": "Brushy Creek, Williamson County", "county": "Williamson", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "US Victory", "description": "Settlers at Kenney's Fort blockhouse on Brushy Creek defended against Comanche raids. The fort served as a frontier defense post in what is now Williamson County."},
    {"name": "San Gabriel River Skirmishes", "date_text": "1840", "year": 1840, "location": "San Gabriel River, Williamson County", "county": "Williamson", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "Inconclusive", "description": "Multiple small engagements between Rangers and Comanche along the San Gabriel River in Williamson County during 1840."},
    {"name": "Comanche Raid on Brushy Creek Settlements", "date_text": "1842", "year": 1842, "location": "Brushy Creek, Williamson County", "county": "Williamson", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked settlements along Brushy Creek, killing settlers and stealing horses."},
    {"name": "Comanche Raids on Williamson County", "date_text": "1860", "year": 1860, "location": "Williamson County, Texas", "county": "Williamson", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raids continued into Williamson County as late as the 1860s, targeting frontier settlements."},

    # New conflicts from Grokipedia research
    {"name": "Austin's Karankawa Expedition", "date_text": "1823", "year": 1823, "location": "Colorado River, Brazoria County", "county": "Brazoria", "tribes": "Karankawa", "us_force_type": "Settlers", "outcome": "US Victory", "description": "Stephen F. Austin organized colonists in an expedition against Karankawa bands raiding along the Colorado River."},
    {"name": "Fredonian Rebellion", "date_text": "December 1826", "year": 1826, "location": "Nacogdoches, Texas", "county": "Nacogdoches", "tribes": "Cherokee", "us_force_type": "Militia", "outcome": "US Victory", "description": "Haden Edwards allied with Cherokee bands in a rebellion against Mexican authority at Nacogdoches. Austin's militia and Mexican troops suppressed the revolt."},
    {"name": "Cordova Rebellion", "date_text": "August 1838", "year": 1838, "location": "Nacogdoches, Texas", "county": "Nacogdoches", "tribes": "Cherokee; Kickapoo; Caddo", "us_force_type": "Militia; Texas Rangers", "outcome": "US Victory", "description": "Vicente Cordova allied with Cherokee and other tribes against the Republic of Texas. The rebellion was suppressed, contributing to the Cherokee expulsion of 1839."},
    {"name": "Battle near the Nueces", "date_text": "1841", "year": 1841, "location": "Nueces River, Texas", "county": "Uvalde", "tribes": "Kiowa; Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Captain Jack Hays and Rangers engaged Kiowa and Comanche warriors near the Nueces River. Kiowa chief Sunboy was killed in the fight."},
    {"name": "Fort Colorado Skirmishes", "date_text": "1844", "year": 1844, "location": "Colorado River, Travis County", "county": "Travis", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "Inconclusive", "description": "Rangers stationed at Fort Colorado near present-day Austin skirmished with Comanche raiding parties."},
    {"name": "Karankawa Final Engagement near Victoria", "date_text": "1840", "year": 1840, "location": "Guadalupe River, Victoria County", "county": "Victoria", "tribes": "Karankawa", "us_force_type": "Settlers; Militia", "outcome": "US Victory", "description": "One of the last engagements with the Karankawa people, who were nearly extinct by this time. Settlers and militia drove remnant bands from the Guadalupe River area."},
    {"name": "Battle of Little Wichita River", "date_text": "July 12, 1870", "year": 1870, "location": "Little Wichita River, Archer County", "county": "Archer", "tribes": "Kiowa", "us_force_type": "Army", "outcome": "Inconclusive", "description": "US Cavalry engaged Kiowa warriors led by Kicking Bird along the Little Wichita River in Archer County."},
    {"name": "Mackenzie's North Fork Red River Raid", "date_text": "September 29, 1872", "year": 1872, "location": "North Fork Red River, Hemphill County", "county": "Hemphill", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Colonel Ranald Mackenzie led the 4th Cavalry in an attack on a large Quahadi Comanche village, capturing over 2,500 horses and destroying the camp. Quanah Parker's band was in the area."},
    {"name": "Battle of Red River (Upper Washita)", "date_text": "August 30, 1874", "year": 1874, "location": "Upper Washita River, Oklahoma", "county": "", "tribes": "Kiowa; Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Colonel Nelson Miles engaged approximately 250 Kiowa and Comanche warriors at the Upper Washita River in the opening engagement of the Red River War."},
    {"name": "Kiowa Raid on Archer County", "date_text": "1870", "year": 1870, "location": "Archer County, Texas", "county": "Archer", "tribes": "Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Kiowa warriors raided frontier settlements in Archer County, north of the Wichita River."},
    {"name": "Comanche Raid on Lampasas County", "date_text": "1860", "year": 1860, "location": "Lampasas County, Texas", "county": "Lampasas", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche warriors raided settlements in Lampasas County near the Hill Country frontier."},
    {"name": "Lone Wolf's Surrender", "date_text": "February 26, 1875", "year": 1875, "location": "Fort Sill, Oklahoma", "county": "", "tribes": "Kiowa", "us_force_type": "Army", "outcome": "US Victory", "description": "Kiowa chief Lone Wolf (Guipago) surrendered with approximately 500 followers at Fort Sill, marking the end of Kiowa resistance in the Red River War."},
    {"name": "Comanche Raid on Travis County", "date_text": "1840", "year": 1840, "location": "Travis County, Texas", "county": "Travis", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked settlements in what would become Travis County, near the new capital of Austin."},
    {"name": "Lipan Apache Raid on Williamson County", "date_text": "1845", "year": 1845, "location": "Williamson County, Texas", "county": "Williamson", "tribes": "Lipan Apache", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Lipan Apache bands raided in western Williamson County, targeting livestock and isolated homesteads."},
    {"name": "San Saba Mission Attack", "date_text": "March 16, 1758", "year": 1758, "location": "San Saba, Menard County", "county": "Menard", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Approximately 2,000 Comanche and allied warriors attacked the Spanish mission at San Saba, killing 11 Spaniards and burning the mission. This halted Spanish expansion inland for decades."},
]


def geocode_location(geolocator, county, location):
    """Geocode a single location."""
    if county:
        search = f"{county} County, Texas, USA"
    elif location:
        search = f"{location}, USA" if "Texas" not in location else f"{location}, USA"
    else:
        return None, None

    try:
        result = geolocator.geocode(search)
        if result:
            return round(result.latitude, 6), round(result.longitude, 6)
        if county:
            result = geolocator.geocode(f"{county} County, Texas, USA")
            if result:
                return round(result.latitude, 6), round(result.longitude, 6)
    except (GeocoderTimedOut, GeocoderServiceError) as e:
        print(f"  Geocode error: {e}")
    return None, None


def assign_region(lat, lon):
    if not lat or not lon:
        return "Unknown"
    if lat > 34:
        return "Panhandle"
    elif lat > 32.5 and lon < -100:
        return "Rolling Plains"
    elif lat > 32.5:
        return "North Texas"
    elif lat > 31 and lon < -101:
        return "Trans-Pecos"
    elif lat > 31 and lon < -99:
        return "Hill Country"
    elif lat > 31 and lon < -96:
        return "Central Texas"
    elif lat > 31:
        return "East Texas"
    elif lat > 29 and lon < -99:
        return "South Texas Plains"
    elif lat > 29 and lon < -96:
        return "South Central Texas"
    elif lon >= -96:
        return "Gulf Coast"
    return "South Texas Plains"


def main():
    print("=== Loading existing CSV ===")
    rows = []
    with open(SEED_PATH, "r") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)
    print(f"  Existing rows: {len(rows)}")

    # Apply fixes
    print("\n=== Applying fixes ===")
    for row in rows:
        if row["name"] in FIXES:
            fix = FIXES[row["name"]]
            for k, v in fix.items():
                row[k] = v
            print(f"  Fixed: {row['name']}")

    # Remove duplicates by name (case-insensitive)
    existing_names = {r["name"].lower() for r in rows}

    # Add new conflicts
    print("\n=== Adding new conflicts ===")
    geolocator = Nominatim(user_agent="texas_conflicts_research/1.0", timeout=10)
    added = 0

    for c in NEW_CONFLICTS:
        if c["name"].lower() in existing_names:
            print(f"  Skip (exists): {c['name']}")
            continue

        # Geocode
        lat, lon = geocode_location(geolocator, c.get("county"), c.get("location"))
        time.sleep(1.1)

        year = c.get("year")
        decade = (year // 10) * 10 if year else None
        region = assign_region(lat, lon)

        rows.append({
            "name": c["name"],
            "date_text": c.get("date_text", ""),
            "year": str(year) if year else "",
            "decade": str(decade) if decade else "",
            "latitude": str(lat) if lat else "",
            "longitude": str(lon) if lon else "",
            "county": c.get("county", ""),
            "region": region,
            "location": c.get("location", ""),
            "tribes": c.get("tribes", ""),
            "us_force_type": c.get("us_force_type", ""),
            "us_casualties": str(c["us_casualties"]) if c.get("us_casualties") else "",
            "native_casualties": str(c["native_casualties"]) if c.get("native_casualties") else "",
            "outcome": c.get("outcome", "Unknown"),
            "description": c.get("description", ""),
            "source_url": c.get("source_url", "https://grokipedia.com/page/Texas%E2%80%93Indian_wars"),
        })
        existing_names.add(c["name"].lower())
        added += 1
        print(f"  Added: {c['name']} ({lat}, {lon})")

    # Re-geocode the fixed Webster Massacre
    print("\n=== Re-geocoding fixed records ===")
    for row in rows:
        if row["name"] in FIXES:
            lat, lon = geocode_location(geolocator, row.get("county"), row.get("location"))
            time.sleep(1.1)
            if lat:
                row["latitude"] = str(lat)
                row["longitude"] = str(lon)
                row["region"] = assign_region(lat, lon)
                print(f"  Re-geocoded: {row['name']} → ({lat}, {lon})")

    # Write updated CSV
    with open(SEED_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n=== Done: {len(rows)} total conflicts ({added} new) ===")


if __name__ == "__main__":
    main()
