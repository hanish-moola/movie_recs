import argparse
import logging
import os
import sys

from pipeline.migrate import run_migrations
from pipeline.pipeline import run_pipeline


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Movie ingestion pipeline")
    parser.add_argument("--dataset1", help="Path to dataset1 CSV")
    parser.add_argument("--dataset2", help="Path to dataset2 CSV/JSON")
    parser.add_argument("--dsn", default=os.environ.get("DATABASE_URL"), help="Postgres DSN")
    parser.add_argument("--migrations-dir", default="migrations", help="Migrations directory")
    parser.add_argument("--limit", type=int, default=None, help="Row limit for dev")
    parser.add_argument("--log-level", default="INFO", help="Log level")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logger = logging.getLogger("pipeline")

    if not args.dsn:
        logger.error("Missing --dsn or DATABASE_URL")
        return 2
    if not args.dataset1 and not args.dataset2:
        logger.error("Provide at least one of --dataset1 or --dataset2")
        return 2

    logger.info("Applying migrations from %s", args.migrations_dir)
    run_migrations(args.dsn, args.migrations_dir)

    if args.dataset1:
        logger.info("Loading dataset1 from %s", args.dataset1)
    if args.dataset2:
        logger.info("Loading dataset2 from %s", args.dataset2)

    run_pipeline(args.dsn, args.dataset1, args.dataset2, args.limit, logger)
    logger.info("Pipeline completed successfully")
    return 0


if __name__ == "__main__":
    sys.exit(main())
