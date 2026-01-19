# Database Query Guide

This guide shows how to connect to and query the PostgreSQL database directly.

## Starting PostgreSQL

### macOS (Homebrew)
```bash
# Start PostgreSQL service
brew services start postgresql@15

# Or start manually (runs in foreground)
postgres -D /opt/homebrew/var/postgresql@15
```

### Linux
```bash
# Start PostgreSQL service
sudo systemctl start postgresql

# Or using service command
sudo service postgresql start
```

### Check if PostgreSQL is running
```bash
# macOS
brew services list | grep postgres

# Linux
sudo systemctl status postgresql

# Or check if port is listening
lsof -i :5432  # macOS
netstat -tuln | grep 5432  # Linux
```

## Connecting to the Database

### Using psql (Command Line)

```bash
# Connect to the movie_recs database
psql -d movie_recs -U postgres

# Or if you need to specify host/port
psql -h localhost -p 5432 -U postgres -d movie_recs

# If you set a password, you'll be prompted
```

### Using Python Script

Create a simple query script:

```python
# query_db.py
from src.movie_recs.frontend.database.postgres_schema import get_session, Movie

session = get_session()

# Example: Get all movies
movies = session.query(Movie).limit(10).all()
for movie in movies:
    print(f"{movie.id}: {movie.title}")

session.close()
```

Run it:
```bash
python query_db.py
```

## Useful Queries

### Basic Queries

```sql
-- Count total movies
SELECT COUNT(*) FROM movies;

-- Get first 10 movies
SELECT id, title, genres, vote_average 
FROM movies 
ORDER BY popularity DESC 
LIMIT 10;

-- Search by title
SELECT id, title, genres, overview 
FROM movies 
WHERE title ILIKE '%spider%' 
LIMIT 10;

-- Filter by genre
SELECT id, title, genres, vote_average 
FROM movies 
WHERE genres ILIKE '%Action%' 
ORDER BY vote_average DESC 
LIMIT 10;

-- Filter by rating
SELECT id, title, vote_average, vote_count 
FROM movies 
WHERE vote_average >= 8.0 
  AND vote_count >= 100 
ORDER BY vote_average DESC;
```

### Advanced Queries

```sql
-- Movies by year
SELECT 
    EXTRACT(YEAR FROM release_date::date) as year,
    COUNT(*) as movie_count
FROM movies
WHERE release_date IS NOT NULL
GROUP BY year
ORDER BY year DESC;

-- Top genres
SELECT 
    unnest(string_to_array(genres, '-')) as genre,
    COUNT(*) as count
FROM movies
WHERE genres IS NOT NULL AND genres != ''
GROUP BY genre
ORDER BY count DESC
LIMIT 10;

-- Average rating by genre
SELECT 
    unnest(string_to_array(genres, '-')) as genre,
    AVG(vote_average) as avg_rating,
    COUNT(*) as count
FROM movies
WHERE genres IS NOT NULL 
  AND genres != ''
  AND vote_count >= 10
GROUP BY genre
HAVING COUNT(*) >= 10
ORDER BY avg_rating DESC;

-- Most popular movies this year
SELECT id, title, popularity, vote_average
FROM movies
WHERE release_date >= '2024-01-01'
ORDER BY popularity DESC
LIMIT 20;
```

### Database Information

```sql
-- Table structure
\d movies

-- Table size
SELECT 
    pg_size_pretty(pg_total_relation_size('movies')) as total_size,
    pg_size_pretty(pg_relation_size('movies')) as table_size,
    pg_size_pretty(pg_indexes_size('movies')) as indexes_size;

-- Index information
SELECT 
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename = 'movies';

-- Row count
SELECT COUNT(*) FROM movies;
```

## Using Database GUI Tools

### pgAdmin
Download from: https://www.pgadmin.org/

Connection settings:
- Host: localhost
- Port: 5432
- Database: movie_recs
- Username: postgres
- Password: (your password)

### DBeaver
Download from: https://dbeaver.io/

1. Create new connection → PostgreSQL
2. Enter connection details
3. Test connection
4. Browse tables and run queries

### TablePlus (macOS)
Download from: https://tableplus.com/

1. Create new connection → PostgreSQL
2. Enter connection details
3. Browse and query visually

## Quick Query Script

Save this as `quick_query.py`:

```python
#!/usr/bin/env python3
"""Quick database query script"""
import sys
from src.movie_recs.frontend.database.postgres_schema import get_session, Movie
from sqlalchemy import func

def main():
    session = get_session()
    
    if len(sys.argv) > 1:
        query = sys.argv[1].lower()
        
        if query == 'count':
            count = session.query(func.count(Movie.id)).scalar()
            print(f"Total movies: {count}")
        
        elif query == 'top10':
            movies = session.query(Movie).order_by(Movie.popularity.desc()).limit(10).all()
            print("\nTop 10 movies by popularity:")
            for m in movies:
                print(f"  {m.title} ({m.popularity:.2f})")
        
        elif query.startswith('search:'):
            term = query.split(':', 1)[1]
            movies = session.query(Movie).filter(
                Movie.title.ilike(f'%{term}%')
            ).limit(10).all()
            print(f"\nMovies matching '{term}':")
            for m in movies:
                print(f"  {m.id}: {m.title}")
        
        else:
            print("Usage:")
            print("  python quick_query.py count")
            print("  python quick_query.py top10")
            print("  python quick_query.py search:spider")
    else:
        count = session.query(func.count(Movie.id)).scalar()
        print(f"Total movies in database: {count}")
        print("\nUsage:")
        print("  python quick_query.py count")
        print("  python quick_query.py top10")
        print("  python quick_query.py search:spider")
    
    session.close()

if __name__ == "__main__":
    main()
```

Usage:
```bash
python quick_query.py count
python quick_query.py top10
python quick_query.py search:batman
```

## Troubleshooting

### Connection refused
```bash
# Check if PostgreSQL is running
brew services list  # macOS
sudo systemctl status postgresql  # Linux

# Start if not running
brew services start postgresql@15  # macOS
sudo systemctl start postgresql  # Linux
```

### Authentication failed
```bash
# Check PostgreSQL user
psql postgres -c "\du"

# Reset password if needed
psql postgres
ALTER USER postgres PASSWORD 'your_password';
```

### Database doesn't exist
```bash
# Create database
createdb movie_recs

# Or using psql
psql postgres
CREATE DATABASE movie_recs;
```

### Permission denied
```bash
# Grant permissions
psql movie_recs
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
```

