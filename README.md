# Texas Indian Conflicts — AI Analytics + Interactive Map

An end-to-end data + AI application covering armed conflicts between American Indians and settlers/soldiers in Texas (1820–1890). Features an interactive zoomable map with drill-down conflict details, powered by a natural language query agent backed by a dbt-modeled PostgreSQL database.

![Stack](https://img.shields.io/badge/React-Leaflet-blue) ![Stack](https://img.shields.io/badge/dbt-PostgreSQL-orange) ![Stack](https://img.shields.io/badge/Claude_API-NL_Agent-purple)

## Features

- **138 geocoded conflicts** spanning 1758–1880, sourced from Grokipedia, TSHA Handbook, and curated historical records
- **Interactive Leaflet map** with clustered markers color-coded by outcome (blue=US Victory, red=Native Victory, yellow=Inconclusive)
- **Click-to-detail panel** showing date, location, tribes, forces, casualties, description, and source links
- **Filter controls** for tribe, force type, outcome, and year range
- **Natural language query agent** (Claude API) that translates questions like "Show me all Comanche raids in the 1860s" into SQL and highlights results on the map
- **dbt data pipeline** with staging → dimension → fact model layers and data quality tests

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│  [NL Query Box: "Show Comanche raids in the 1860s..." ] │
│  [Filter: Tribe ▼] [Force ▼] [Outcome ▼] [Years]       │
├───────────────────────────────┬─────────────────────────┤
│                               │  CONFLICT DETAIL        │
│   Interactive Leaflet Map     │  Battle of Plum Creek   │
│   (Texas bounds)              │  Aug 12, 1840           │
│                               │  Caldwell County        │
│   ● ● ●  clustered markers   │  Comanche vs Rangers    │
│      ●                        │  Outcome: US Victory    │
│   ●    ●●                     │  Casualties: 7 / 80+    │
│                               │  [Description text...]  │
│                               │  [Source: TSHA →]       │
└───────────────────────────────┴─────────────────────────┘
```

## Tech Stack

| Layer | Tool |
|---|---|
| Database | PostgreSQL 16 |
| Transformation | dbt (dbt-postgres) |
| Geocoding | Nominatim (geopy) |
| Scraping | Python + BeautifulSoup |
| Map UI | React + Leaflet.js + leaflet.markercluster |
| NL Agent | Claude API (claude-sonnet-4-20250514) |
| Styling | Tailwind CSS v4 |
| Backend API | Express.js + node-postgres |
| Build | Vite |

## Quick Start

### Prerequisites

- PostgreSQL 16+ running locally
- Node.js 18+
- Python 3.10+ with pip
- Anthropic API key in `~/.env` (`ANTHROPIC_API_KEY=sk-...`)

### 1. Database Setup

```bash
psql -c "CREATE DATABASE texas_conflicts;" postgresql://localhost:5432/postgres
```

### 2. Python Environment & Data Pipeline

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install beautifulsoup4 geopy psycopg2-binary dbt-postgres requests

# Scrape data from Grokipedia
python scraper/scrape_grokipedia.py

# Build seed CSV (curated dataset + geocoding)
python scraper/build_seed_csv.py

# Add supplemental conflicts
python scraper/add_conflicts.py
```

### 3. dbt Models

```bash
cd texas_conflicts_dbt
dbt seed --profiles-dir .
dbt build --profiles-dir .
```

Verify: `psql texas_conflicts -c "SELECT count(*) FROM fct_conflicts;"` → 138 rows

### 4. Run the App

```bash
cd map-app
npm install
node server/index.js &    # API server on :3001
npm run dev               # Vite dev server on :5173
```

Open http://localhost:5173

## Project Structure

```
├── CLAUDE.md                          # AI assistant instructions
├── README.md                          # This file
├── scraper/
│   ├── scrape_wikipedia.py            # Wikipedia table scraper
│   ├── scrape_grokipedia.py           # Grokipedia scraper (main data source)
│   ├── build_seed_csv.py              # Curated dataset + geocoding pipeline
│   ├── add_conflicts.py               # Supplemental conflicts & fixes
│   ├── grokipedia_raw.html            # Cached source page
│   └── grokipedia_conflicts.json      # Scraped conflict data
├── texas_conflicts_dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   ├── seeds/
│   │   └── texas_conflicts_raw.csv    # 138 geocoded conflicts
│   ├── models/
│   │   ├── staging/                   # stg_conflicts_raw, stg_tribes, stg_locations
│   │   ├── dimensions/                # dim_tribes, dim_locations, dim_forces, dim_outcomes
│   │   └── facts/                     # fct_conflicts, fct_casualties
│   └── tests/                         # Data quality assertions
└── map-app/
    ├── src/
    │   ├── App.jsx                    # Main layout
    │   ├── MapView.jsx                # Leaflet map with clustered markers
    │   ├── ConflictDetail.jsx         # Right panel drill-down
    │   ├── FilterBar.jsx              # Tribe/force/outcome/year filters
    │   ├── QueryBox.jsx               # NL query input
    │   ├── ErrorBoundary.jsx          # React error boundary
    │   └── api.js                     # API client
    └── server/
        ├── index.js                   # Express API server
        └── agent.js                   # Claude NL→SQL agent
```

## Database Schema

### fct_conflicts (main fact table)

| Column | Type | Description |
|---|---|---|
| conflict_id | int | Primary key |
| name | text | e.g. "Battle of Plum Creek" |
| date_text | text | Original date string |
| conflict_date | date | Parsed date (nullable) |
| year | int | Year of conflict |
| decade | int | e.g. 1840, 1850 |
| latitude | numeric | Geocoded latitude |
| longitude | numeric | Geocoded longitude |
| county | text | Texas county |
| region | text | e.g. "Hill Country", "Panhandle" |
| tribe_ids | int[] | FK array → dim_tribes |
| us_force_type | text | Army, Texas Rangers, Settlers, etc. |
| outcome | text | US Victory, Native Victory, Inconclusive |
| us_casualties | int | US/Texan casualties |
| native_casualties | int | Native casualties |
| description | text | Historical description |
| source_url | text | Source reference |

### Dimension Tables

- **dim_tribes** — 19 tribes with group classification (Southern Plains, Apache, Displaced Eastern, etc.)
- **dim_locations** — 80 unique counties with lat/lon
- **dim_forces** — 5 force types (Army, Texas Rangers, Settlers, Militia, Unknown)
- **dim_outcomes** — 4 outcome types

## NL Query Examples

- "Show me all Comanche raids in the 1860s"
- "Which county had the most conflicts?"
- "What battles involved the Texas Rangers north of San Antonio?"
- "Show conflicts where native forces won"
- "List all engagements in the Hill Country between 1850 and 1875"

## Data Sources

- [Grokipedia — Texas–Indian wars](https://grokipedia.com/page/Texas%E2%80%93Indian_wars)
- [TSHA Handbook of Texas](https://www.tshaonline.org/handbook)
- Curated historical records from U.S. Army CMH, Texas Ranger logs, and Indian Depredation Claims
