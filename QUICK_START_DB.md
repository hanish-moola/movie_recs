# Quick Start: Running PostgreSQL Database

## Step 1: Install PostgreSQL (if not installed)

```bash
brew install postgresql@15
```

## Step 2: Start PostgreSQL

```bash
brew services start postgresql@15
```

Or use the convenience script:
```bash
./scripts/start_postgres.sh
```

## Step 3: Create Database (first time only)

```bash
createdb movie_recs
```

## Step 4: Connect and Query

### Option A: Using psql (Command Line)

```bash
psql -d movie_recs
```

Once connected, try these queries:

```sql
-- Count movies
SELECT COUNT(*) FROM movies;

-- See first 10 movies
SELECT id, title, genres, vote_average 
FROM movies 
LIMIT 10;

-- Search for a movie
SELECT id, title, overview 
FROM movies 
WHERE title ILIKE '%spider%' 
LIMIT 5;

-- Exit psql
\q
```

### Option B: Using Python

```python
from src.movie_recs.frontend.database.postgres_schema import get_session, Movie

session = get_session()

# Count movies
count = session.query(Movie).count()
print(f"Total movies: {count}")

# Get top 10 by popularity
top_movies = session.query(Movie).order_by(Movie.popularity.desc()).limit(10).all()
for movie in top_movies:
    print(f"{movie.title} - {movie.popularity}")

session.close()
```

## Quick Reference

**Start PostgreSQL:**
```bash
brew services start postgresql@15
```

**Stop PostgreSQL:**
```bash
brew services stop postgresql@15
```

**Check if running:**
```bash
brew services list | grep postgres
```

**Connect to database:**
```bash
psql -d movie_recs
```

**Load data (after connecting):**
```bash
python scripts/load_movies_to_postgres.py
```

## Common psql Commands

- `\q` - Quit
- `\d` - List tables
- `\d movies` - Describe movies table
- `\dt` - List all tables
- `\l` - List databases
- `\c movie_recs` - Connect to movie_recs database
- `\?` - Show help

## Troubleshooting

**PostgreSQL not starting:**
```bash
# Check logs
tail -f /opt/homebrew/var/log/postgresql@15.log

# Try manual start
postgres -D /opt/homebrew/var/postgresql@15
```

**Can't connect:**
- Make sure PostgreSQL is running: `brew services list`
- Check if database exists: `psql -l | grep movie_recs`
- Create database: `createdb movie_recs`

**Permission errors:**
```bash
# Grant permissions
psql postgres
ALTER USER postgres WITH SUPERUSER;
```

