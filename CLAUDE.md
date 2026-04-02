# Texas Indian Conflicts — AI Analytics + Interactive Map

## Project Overview

Build an end-to-end data + AI application covering armed conflicts between
American Indians and settlers/soldiers in Texas. The deliverable is an
interactive zoomable map with drill-down conflict details, powered by a
natural language query agent backed by a dbt-modeled PostgreSQL database.

---

## Goals

1. **Curate a structured dataset** of Texas Indian conflicts (~400–600 rows)
   with geocoded coordinates, dates, tribes, forces, casualties, and outcomes.
2. **Model the data with dbt** in PostgreSQL using staging → dimension → fact
   layers.
3. **Build an interactive React map** (Leaflet.js) with clustered markers,
   drill-down panels, and filter controls.
4. **Wire in an NL query agent** (Claude API) so users can ask natural language
   questions that translate to SQL and highlight results on the map.

---

## Tech Stack

| Layer | Tool |
|---|---|
| Database | PostgreSQL (local, `postgresql://arthursherman@localhost:5432/`) |
| Transformation | dbt (dbt-postgres) |
| Geocoding | Nominatim (OSM) or Google Geocoding API |
| Scraping | Python + BeautifulSoup / requests |
| Map UI | React + Leaflet.js (react-leaflet) |
| NL Agent | Claude API (claude-sonnet-4-20250514) |
| Styling | Tailwind CSS |

---

## Data Sources

| Source | URL | Notes |
|---|---|---|
| Wikipedia Texas Indian Wars | https://en.wikipedia.org/wiki/List_of_Indian_wars | Structured tables, scrapable |
| TSHA Handbook of Texas | https://www.tshaonline.org/handbook | Most authoritative; one article per conflict |
| U.S. Army CMH | https://history.army.mil | Frontier campaign records |
| Indian Depredation Claims | National Archives | Victim claims with dates/locations/tribes |
| Texas Ranger Records | https://www.tsl.texas.gov/ranger | Engagement logs |

Start with Wikipedia for the seed dataset, enrich with TSHA for descriptions
and source URLs.

---

## Database

- **Instance:** `postgresql://arthursherman@localhost:5432/`
- **Target database:** `texas_conflicts` (create if not exists)
- **PostGIS extension:** Enable for geo queries (`CREATE EXTENSION postgis;`)

---

## dbt Project Structure

```
texas_conflicts_dbt/
├── dbt_project.yml
├── profiles.yml          # points to local postgres
├── models/
│   ├── staging/
│   │   ├── stg_conflicts_raw.sql       # raw scraped data
│   │   ├── stg_tribes.sql              # distinct tribes extracted
│   │   └── stg_locations.sql           # geocoded place names
│   ├── dimensions/
│   │   ├── dim_tribes.sql              # tribe dimension
│   │   ├── dim_locations.sql           # location dim w/ lat/lon
│   │   ├── dim_forces.sql              # US Army / Rangers / Settlers
│   │   └── dim_outcomes.sql            # outcome taxonomy
│   └── facts/
│       ├── fct_conflicts.sql           # main fact table
│       └── fct_casualties.sql          # casualty detail
├── seeds/
│   └── texas_conflicts_raw.csv         # output of scrape script
└── tests/
    ├── assert_lat_lon_not_null.sql
    └── assert_valid_year_range.sql
```

---

## Key Schema: `fct_conflicts`

```sql
conflict_id        SERIAL PRIMARY KEY
name               TEXT           -- e.g. "Battle of Plum Creek"
date_text          TEXT           -- original date string
conflict_date      DATE           -- parsed date (nullable)
year               INT
decade             INT            -- e.g. 1840, 1850
latitude           NUMERIC(9,6)
longitude          NUMERIC(9,6)
county             TEXT
region             TEXT           -- e.g. "South Texas Plains", "Hill Country"
tribe_ids          INT[]          -- FK array → dim_tribes
us_force_type      TEXT           -- 'Army', 'Texas Rangers', 'Settlers', 'Mixed'
us_commander       TEXT
native_leader      TEXT
us_casualties      INT
native_casualties  INT
outcome            TEXT           -- 'US Victory', 'Native Victory', 'Inconclusive'
description        TEXT
source_url         TEXT
created_at         TIMESTAMP DEFAULT now()
```

---

## Build Plan

### Phase 1 — Data Curation
- [ ] Write Python scraper: Wikipedia Texas conflicts tables → raw CSV
- [ ] Enrich with TSHA article scraper for descriptions + source URLs
- [ ] Geocode location strings → lat/lon using Nominatim
- [ ] Output: `seeds/texas_conflicts_raw.csv`

### Phase 2 — dbt Models
- [ ] Create `texas_conflicts` database + enable PostGIS
- [ ] Initialize dbt project (`dbt init texas_conflicts_dbt`)
- [ ] Build staging models from seed CSV
- [ ] Build dimension tables (tribes, locations, forces, outcomes)
- [ ] Build `fct_conflicts` and `fct_casualties`
- [ ] Write dbt tests for data quality
- [ ] Run `dbt build` — verify all models pass

### Phase 3 — Interactive Map
- [ ] React app with react-leaflet
- [ ] Clustered markers, color-coded by decade or outcome
- [ ] Click marker → right-panel drill-down (name, date, tribe, forces,
      casualties, outcome, description, source link)
- [ ] Filter controls: date range slider, tribe multi-select, force type,
      outcome
- [ ] Search/highlight: NL query results highlight matching markers

### Phase 4 — NL Agent
- [ ] System prompt: schema context for `fct_conflicts` + dims
- [ ] NL → SQL via Claude API
- [ ] SQL executed against PostgreSQL
- [ ] Results returned as JSON → map highlights matching conflict_ids
- [ ] Example queries to support:
  - "Show me all Comanche raids in the 1860s"
  - "Which county had the most conflicts?"
  - "What battles involved the Texas Rangers north of San Antonio?"
  - "Show conflicts where native forces won"
  - "List all engagements in the Hill Country between 1850 and 1875"

---

## NL Agent — System Prompt Skeleton

```
You are a SQL analyst for a database of historical armed conflicts between
American Indians and settlers/soldiers in Texas (1820–1890).

Database: texas_conflicts (PostgreSQL)
Primary table: fct_conflicts
Key columns: name, conflict_date, year, decade, latitude, longitude,
             county, region, tribe_ids, us_force_type, outcome,
             us_casualties, native_casualties, description

Rules:
- Always return valid PostgreSQL SQL
- Always include conflict_id in SELECT so results can be mapped
- For tribal filters, JOIN to dim_tribes on tribe_ids @> ARRAY[tribe_id]
- Limit results to 500 rows max
- Return ONLY the SQL query, no explanation

User question: {user_question}
```

---

## Map UI — Component Sketch

```
┌─────────────────────────────────────────────────────────┐
│  [NL Query Box: "Show Comanche raids in the 1860s..." ]  │
│  [Filter: Decade ▼] [Tribe ▼] [Force ▼] [Outcome ▼]    │
├───────────────────────────────┬─────────────────────────┤
│                               │  CONFLICT DETAIL        │
│   Interactive Leaflet Map     │  ─────────────────────  │
│   (Texas bounds)              │  Battle of Plum Creek   │
│                               │  Aug 12, 1840           │
│   ● ● ●  clustered markers   │  Gonzales County        │
│      ●                        │  Comanche vs Rangers    │
│   ●    ●●                     │  Outcome: US Victory    │
│                               │  Casualties: 12 / 80+   │
│                               │  ─────────────────────  │
│                               │  [Description text...]  │
│                               │  [Source: TSHA →]       │
└───────────────────────────────┴─────────────────────────┘
```

---

## File Locations (Mac)

```
~/projects/texas-conflicts/
├── CLAUDE.md                    ← this file
├── scraper/
│   ├── scrape_wikipedia.py
│   ├── scrape_tsha.py
│   └── geocode.py
├── texas_conflicts_dbt/         ← dbt project
└── map-app/                     ← React frontend
```

---

## Notes

- Time period focus: **1820–1890** (Spanish/Mexican land grant era through
  end of major frontier conflicts)
- Major tribes involved: Comanche, Kiowa, Apache, Tonkawa, Karankawa,
  Wichita, Kickapoo, Cherokee (East Texas)
- Key campaigns to include: Red River War (1874–75), Council House Fight
  (1840), Battle of Plum Creek (1840), Salt Creek Massacre (1871),
  Adobe Walls (1874)
- Consider a `is_major_battle` boolean flag for UI emphasis
- PostGIS enables future geo queries: "conflicts within 50 miles of Austin"
