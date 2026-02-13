# PostgreSQL Setup

This doc covers local Postgres setup and a few common queries. It’s intentionally short; if you need more, add it here rather than creating another DB guide.

## Install

### macOS (Homebrew)
```bash
brew install postgresql@15
brew services start postgresql@15
```

### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### Windows
Download from the official installer: https://www.postgresql.org/download/windows/

## Create Database

```bash
createdb movie_recs
```

## Environment Variables (Optional)

```bash
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432
export POSTGRES_DB=movie_recs
export POSTGRES_USER=postgres
export POSTGRES_PASSWORD=postgres
```

## Load Data

```bash
export DATABASE_URL=postgresql://localhost/movie_recs
python pipeline/migrate.py
python pipeline/run_pipeline.py --dataset1 raw_data/movies_dataset.csv --dsn $DATABASE_URL
python pipeline/run_pipeline.py --dataset2 raw_data/10k_tmdb_dataset.csv --dsn $DATABASE_URL
```

## Quick Checks

```bash
psql movie_recs -c "SELECT COUNT(*) FROM movies;"
```

## Common Queries

```sql
-- Top movies by popularity
SELECT id, title, popularity
FROM movies
ORDER BY popularity DESC
LIMIT 10;

-- Search by title
SELECT id, title, overview
FROM movies
WHERE title ILIKE '%spider%'
LIMIT 10;
```

## Troubleshooting

- If Postgres isn’t running: `brew services list` (macOS) or `sudo systemctl status postgresql` (Linux)
- If the DB doesn’t exist: `createdb movie_recs`
