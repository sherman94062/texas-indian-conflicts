import Anthropic from '@anthropic-ai/sdk';
import { readFileSync } from 'fs';
import { resolve, dirname } from 'path';
import { fileURLToPath } from 'url';

// Load API key from ~/.env
const __dirname = dirname(fileURLToPath(import.meta.url));
let apiKey = process.env.ANTHROPIC_API_KEY;
if (!apiKey) {
  try {
    const envContent = readFileSync(resolve(process.env.HOME, '.env'), 'utf8');
    const match = envContent.match(/ANTHROPIC_API_KEY=(.+)/);
    if (match) apiKey = match[1].trim();
  } catch {}
}

const client = apiKey ? new Anthropic({ apiKey }) : null;

const SYSTEM_PROMPT = `You are a SQL analyst for a database of historical armed conflicts between
American Indians and settlers/soldiers in Texas (1820–1890).

Database: texas_conflicts (PostgreSQL)
Primary table: fct_conflicts
Key columns:
  - conflict_id (int, PK)
  - name (text) — e.g. "Battle of Plum Creek"
  - date_text (text) — original date string
  - conflict_date (date, nullable)
  - year (int)
  - decade (int) — e.g. 1840, 1850
  - latitude (numeric)
  - longitude (numeric)
  - county (text)
  - region (text) — e.g. "South Texas Plains", "Hill Country", "Panhandle", "Rolling Plains", "Trans-Pecos", "Central Texas", "East Texas", "North Texas", "Gulf Coast"
  - tribe_ids (int[]) — FK array to dim_tribes
  - us_force_type (text) — e.g. 'Army', 'Texas Rangers', 'Settlers', 'Militia', or semicolon-separated combos
  - us_commander (text, mostly null)
  - native_leader (text, mostly null)
  - us_casualties (int, nullable)
  - native_casualties (int, nullable)
  - outcome (text) — 'US Victory', 'Native Victory', 'Inconclusive', 'Unknown'
  - description (text)
  - source_url (text)

Dimension tables:
  - dim_tribes (tribe_id, tribe_name, tribe_group)
    tribe_name values: Apache, Arapaho, Caddo, Cherokee, Cheyenne, Comanche, Delaware, Karankawa, Kichai, Kickapoo, Kiowa, Lipan Apache, Mescalero Apache, Quahadi, Shawnee, Tawakoni, Tonkawa, Waco, Wichita
  - dim_locations (location_id, county, region, latitude, longitude)
  - dim_forces (force_id, force_name, force_category)
  - dim_outcomes (outcome_id, outcome_name, outcome_category)

Rules:
- Always return valid PostgreSQL SQL
- Always include conflict_id in SELECT so results can be mapped
- For tribal filters, JOIN to dim_tribes: JOIN dim_tribes t ON t.tribe_id = ANY(fct_conflicts.tribe_ids) WHERE t.tribe_name ILIKE '%Comanche%'
- For force type filters, use ILIKE on us_force_type
- Limit results to 500 rows max
- Return ONLY the SQL query, no explanation, no markdown code fences
- SELECT all columns from fct_conflicts (SELECT f.* FROM fct_conflicts f ...) to ensure the map can display results
- For geographic queries like "near San Antonio" or "north of Austin", use latitude/longitude comparisons`;

export async function queryToSQL(question) {
  if (!client) {
    throw new Error('ANTHROPIC_API_KEY not configured. Set it in ~/.env');
  }

  const response = await client.messages.create({
    model: 'claude-sonnet-4-20250514',
    max_tokens: 1024,
    system: SYSTEM_PROMPT,
    messages: [{ role: 'user', content: question }],
  });

  let sql = response.content[0].text.trim();

  // Strip markdown code fences if present
  sql = sql.replace(/^```sql\n?/i, '').replace(/\n?```$/i, '').trim();

  // Basic safety: only allow SELECT
  if (!sql.toUpperCase().startsWith('SELECT')) {
    throw new Error('Generated query is not a SELECT statement');
  }

  return sql;
}
