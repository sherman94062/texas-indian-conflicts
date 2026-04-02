import express from 'express';
import pg from 'pg';
import cors from 'cors';
import { queryToSQL } from './agent.js';

const { Pool } = pg;

const pool = new Pool({
  host: 'localhost',
  port: 5432,
  user: 'arthursherman',
  database: 'texas_conflicts',
});

const app = express();
app.use(cors());
app.use(express.json());

// GET /api/conflicts — list all conflicts with optional filters
app.get('/api/conflicts', async (req, res) => {
  try {
    const { tribe, force, outcome, yearMin, yearMax } = req.query;
    let query = `SELECT f.*,
      (SELECT string_agg(t.tribe_name, '; ' ORDER BY t.tribe_name)
       FROM dim_tribes t WHERE t.tribe_id = ANY(f.tribe_ids)) as tribes
      FROM fct_conflicts f WHERE 1=1`;
    const params = [];
    let idx = 1;

    if (yearMin) {
      query += ` AND year >= $${idx++}`;
      params.push(parseInt(yearMin));
    }
    if (yearMax) {
      query += ` AND year <= $${idx++}`;
      params.push(parseInt(yearMax));
    }
    if (outcome) {
      query += ` AND outcome = $${idx++}`;
      params.push(outcome);
    }
    if (force) {
      query += ` AND us_force_type ILIKE $${idx++}`;
      params.push(`%${force}%`);
    }
    if (tribe) {
      query += ` AND conflict_id IN (
        SELECT f.conflict_id FROM fct_conflicts f
        JOIN dim_tribes t ON t.tribe_id = ANY(f.tribe_ids)
        WHERE t.tribe_name ILIKE $${idx++}
      )`;
      params.push(`%${tribe}%`);
    }

    query += ' ORDER BY year, name LIMIT 500';

    const result = await pool.query(query, params);
    res.json(result.rows);
  } catch (err) {
    console.error('Error fetching conflicts:', err);
    res.status(500).json({ error: err.message });
  }
});

// GET /api/filters — get distinct filter options
app.get('/api/filters', async (req, res) => {
  try {
    const [tribes, forces, outcomes, decades] = await Promise.all([
      pool.query('SELECT tribe_name FROM dim_tribes ORDER BY tribe_name'),
      pool.query('SELECT DISTINCT force_name FROM dim_forces ORDER BY force_name'),
      pool.query('SELECT DISTINCT outcome_name FROM dim_outcomes ORDER BY outcome_name'),
      pool.query('SELECT DISTINCT decade FROM fct_conflicts WHERE decade IS NOT NULL ORDER BY decade'),
    ]);

    res.json({
      tribes: tribes.rows.map(r => r.tribe_name),
      forces: forces.rows.map(r => r.force_name),
      outcomes: outcomes.rows.map(r => r.outcome_name),
      decades: decades.rows.map(r => r.decade),
    });
  } catch (err) {
    console.error('Error fetching filters:', err);
    res.status(500).json({ error: err.message });
  }
});

// POST /api/query — natural language query
app.post('/api/query', async (req, res) => {
  try {
    const { question } = req.body;
    if (!question) {
      return res.status(400).json({ error: 'No question provided' });
    }

    const sql = await queryToSQL(question);
    if (!sql) {
      return res.json({ error: 'Could not generate SQL from question', results: [] });
    }

    console.log('NL Query:', question);
    console.log('Generated SQL:', sql);

    const result = await pool.query(sql);
    res.json({ sql, results: result.rows });
  } catch (err) {
    console.error('Query error:', err);
    res.json({ error: err.message, results: [] });
  }
});

const PORT = process.env.PORT || 3001;
app.listen(PORT, () => {
  console.log(`API server running on http://localhost:${PORT}`);
});
