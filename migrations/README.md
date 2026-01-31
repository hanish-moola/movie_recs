# Migrations

SQL schema migrations for the movie recommender database.

## How to apply
Set your database connection:
```bash
export DATABASE_URL=postgres://localhost/movie_recs
```

Apply migrations in order:
```bash
python pipeline/migrate.py
```

## Files
- `001_create_movie_schema.sql` core tables and constraints
- `002_create_indexes.sql` indexes for query performance

## Notes
- Migrations are tracked in `schema_migrations` in Postgres.
