# Pipeline

Simple ingestion pipeline for loading movie datasets into Postgres.

## Files
- `run_pipeline.py` CLI entrypoint
- `pipeline.py` data loading, normalization, and upserts
- `migrate.py` applies SQL migrations in `migrations/`

## Behavior
- You can load one dataset at a time; the pipeline only processes what you pass.
- Re-running the pipeline is safe (uses UPSERTs / ON CONFLICT DO NOTHING).
- Dataset1 is treated as the rich source when it includes `id`, `genres`, `keywords`, `production_companies`, `credits`, and `recommendations`.
- Delimited list fields in dataset1 use `-` as the separator.
- Dataset2 can be a simple file (title/overview/popularity/etc); it will still load into movies using natural keys.

## Usage
Set your database connection:
```bash
export DATABASE_URL=postgres://localhost/movie_recs
```

Run migrations:
```bash
python pipeline/migrate.py
```

Load dataset1 only:
```bash
python pipeline/run_pipeline.py --dataset1 raw_data/movies_dataset.csv --dsn $DATABASE_URL
```

Load dataset2 only:
```bash
python pipeline/run_pipeline.py --dataset2 raw_data/10k_tmdb_dataset.csv --dsn $DATABASE_URL
```

Load both (if desired):
```bash
python pipeline/run_pipeline.py \
  --dataset1 raw_data/movies_dataset.csv \
  --dataset2 raw_data/10k_tmdb_dataset.csv \
  --dsn $DATABASE_URL
```

## Validations
The pipeline checks for duplicate `tmdb_id` values and orphan join rows, and logs row counts.
