# PostgreSQL Setup Guide

This guide explains how to set up PostgreSQL for storing movie metadata in the Movie Recommender application.

## Prerequisites

- PostgreSQL installed and running
- Python dependencies installed (`poetry install`)

## Installation

### macOS (using Homebrew)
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
Download and install from: https://www.postgresql.org/download/windows/

## Database Setup

1. **Create database:**
   ```bash
   createdb movie_recs
   ```

   Or using psql:
   ```bash
   psql postgres
   CREATE DATABASE movie_recs;
   \q
   ```

2. **Set environment variables (optional):**
   ```bash
   export POSTGRES_HOST=localhost
   export POSTGRES_PORT=5432
   export POSTGRES_DB=movie_recs
   export POSTGRES_USER=postgres
   export POSTGRES_PASSWORD=postgres
   ```

   Or create a `.env` file:
   ```
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432
   POSTGRES_DB=movie_recs
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=postgres
   ```

   Default values are used if environment variables are not set.

## Loading Data

1. **Ensure CSV files are in place:**
   - `raw_data/movies_dataset.csv`
   - `raw_data/10k_tmdb_dataset.csv`

2. **Run migrations and load data (idempotent):**
   ```bash
   export DATABASE_URL=postgres://localhost/movie_recs
   python pipeline/migrate.py
   python pipeline/run_pipeline.py --dataset1 raw_data/movies_dataset.csv --dsn $DATABASE_URL
   python pipeline/run_pipeline.py --dataset2 raw_data/10k_tmdb_dataset.csv --dsn $DATABASE_URL
   ```

   You can load one dataset at a time or both. Re-running the pipeline will not create duplicates.

## Verification

Check that data was loaded:
```bash
psql movie_recs -c "SELECT COUNT(*) FROM movies;"
```

You should see the number of movies loaded.

## Using PostgreSQL in the App

The Streamlit app will automatically use PostgreSQL if:
1. `USE_POSTGRES=true` (default) in config or environment
2. PostgreSQL connection is successful
3. Movies table exists and has data

If PostgreSQL is unavailable, the app falls back to CSV files.

## Troubleshooting

### Connection refused
- Ensure PostgreSQL is running: `brew services list` (macOS) or `sudo systemctl status postgresql` (Linux)
- Check connection settings in `src/movie_recs/frontend/config.py`

### Authentication failed
- Verify username and password
- Check PostgreSQL authentication settings in `pg_hba.conf`

### Database doesn't exist
- Create it: `createdb movie_recs`

### Permission denied
- Ensure user has CREATE and INSERT permissions
- Grant permissions: `GRANT ALL PRIVILEGES ON DATABASE movie_recs TO postgres;`

### Slow queries
- Ensure indexes are created (they should be created automatically)
- Check with: `\d movies` in psql to see indexes

## Performance Benefits

Using PostgreSQL provides:
- **Faster searches**: Indexed queries vs. in-memory DataFrame filtering
- **Better scalability**: Can handle millions of movies efficiently
- **Advanced filtering**: Database-level filtering reduces memory usage
- **Concurrent access**: Multiple users can query simultaneously

## Migration from CSV

If you're already using CSV files:
1. Set up PostgreSQL (steps above)
2. Load data using the script
3. The app will automatically use PostgreSQL
4. CSV files remain as backup/fallback

## Production Considerations

For production deployments:
- Use connection pooling
- Set up proper authentication
- Configure backups
- Monitor query performance
- Consider read replicas for scaling
