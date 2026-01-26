"""Wrapper for the unified migrations + ingestion pipeline."""
import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.movie_recs.frontend.config import (
    MOVIES_DATASET_PATH,
    TMDB_DATASET_PATH,
    POSTGRES_CONNECTION_STRING,
)
from pipeline.migrate import run_migrations
from pipeline.pipeline import run_pipeline


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load movie datasets into Postgres")
    parser.add_argument("--dataset1", default=None, help="Path to dataset1 CSV")
    parser.add_argument("--dataset2", default=None, help="Path to dataset2 CSV/JSON")
    parser.add_argument(
        "--dsn",
        default=POSTGRES_CONNECTION_STRING,
        help="Postgres DSN (defaults to config)",
    )
    parser.add_argument("--limit", type=int, default=None, help="Row limit for dev")
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    dataset1 = args.dataset1 or (str(MOVIES_DATASET_PATH) if MOVIES_DATASET_PATH.exists() else None)
    dataset2 = args.dataset2 or (str(TMDB_DATASET_PATH) if TMDB_DATASET_PATH.exists() else None)

    if not dataset1 and not dataset2:
        raise SystemExit("No datasets found. Provide --dataset1 and/or --dataset2.")

    run_migrations(args.dsn, "migrations")
    run_pipeline(args.dsn, dataset1, dataset2, args.limit, _SimpleLogger())


class _SimpleLogger:
    def info(self, msg, *args):
        print(msg % args if args else msg)

    def warning(self, msg, *args):
        print(msg % args if args else msg)

    def error(self, msg, *args):
        print(msg % args if args else msg)


if __name__ == "__main__":
    main()
