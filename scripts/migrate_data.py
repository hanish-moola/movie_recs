#!/usr/bin/env python3
"""Migrate movie data from CSV and user data from SQLite to PostgreSQL."""
import asyncio
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.config import (
    DATABASE_PATH,
    DATABASE_URL,
    MOVIES_DATASET_PATH,
    TMDB_DATASET_PATH,
)
from api.services.movie_service import LANGUAGE_NAMES

# Batch size for bulk inserts
BATCH_SIZE = 1000


def parse_date(date_str) -> datetime | None:
    """Parse date string to datetime object."""
    if pd.isna(date_str) or not date_str:
        return None
    try:
        return pd.to_datetime(date_str, errors="coerce")
    except Exception:
        return None


def parse_genres(genres_str: str) -> list[str]:
    """Parse genres string to list."""
    if not genres_str or pd.isna(genres_str):
        return []
    if "-" in genres_str:
        return [g.strip() for g in genres_str.split("-") if g.strip()]
    elif "," in genres_str:
        return [g.strip() for g in genres_str.split(",") if g.strip()]
    return [genres_str.strip()] if genres_str.strip() else []


def parse_list_field(field_str: str, separator: str = "-") -> list[str]:
    """Parse a dash/comma separated string to list."""
    if not field_str or pd.isna(field_str):
        return []
    if separator in field_str:
        return [item.strip() for item in field_str.split(separator) if item.strip()]
    return [field_str.strip()] if field_str.strip() else []


def safe_int(value) -> int | None:
    """Safely convert to integer."""
    if pd.isna(value):
        return None
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def safe_float(value) -> float | None:
    """Safely convert to float."""
    if pd.isna(value):
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def load_csv_data() -> pd.DataFrame:
    """Load and combine movie data from CSV files."""
    movies_list = []

    if MOVIES_DATASET_PATH.exists():
        print(f"Loading {MOVIES_DATASET_PATH}...")
        try:
            df1 = pd.read_csv(MOVIES_DATASET_PATH)
            if "id" in df1.columns and "title" in df1.columns:
                df1 = df1.rename(columns={"id": "movie_id"})
                df1["source"] = "movies_dataset"
                movies_list.append(df1)
                print(f"  Loaded {len(df1)} movies from movies_dataset.csv")
        except Exception as e:
            print(f"  Error loading movies_dataset.csv: {e}")

    if TMDB_DATASET_PATH.exists():
        print(f"Loading {TMDB_DATASET_PATH}...")
        try:
            df2 = pd.read_csv(TMDB_DATASET_PATH)
            if "index" in df2.columns:
                df2 = df2.rename(columns={"index": "movie_id"})
            elif "id" in df2.columns:
                df2 = df2.rename(columns={"id": "movie_id"})
            df2["source"] = "tmdb_dataset"
            movies_list.append(df2)
            print(f"  Loaded {len(df2)} movies from 10k_tmdb_dataset.csv")
        except Exception as e:
            print(f"  Error loading 10k_tmdb_dataset.csv: {e}")

    if not movies_list:
        return pd.DataFrame()

    combined_df = pd.concat(movies_list, ignore_index=True)

    # Handle duplicates - keep first occurrence
    if "movie_id" in combined_df.columns:
        before = len(combined_df)
        combined_df = combined_df.drop_duplicates(subset=["movie_id"], keep="first")
        print(f"Removed {before - len(combined_df)} duplicate movies")

    return combined_df


async def migrate_languages(session: AsyncSession, df: pd.DataFrame):
    """Insert language lookup data."""
    print("\nMigrating languages...")

    # Collect all unique language codes from CSV data
    csv_languages = set()
    if "original_language" in df.columns:
        for lang in df["original_language"].dropna().unique():
            if lang and str(lang).strip():
                csv_languages.add(str(lang).strip())

    # Merge with known languages
    all_languages = dict(LANGUAGE_NAMES)

    # Add any CSV languages not in our known list
    unknown_codes = csv_languages - set(all_languages.keys())
    if unknown_codes:
        print(f"  Found {len(unknown_codes)} language codes not in known list: {sorted(unknown_codes)[:20]}...")
        for code in unknown_codes:
            # Use code as placeholder name for unknown languages
            all_languages[code] = code.upper()

    # Insert all language codes
    for code, name in all_languages.items():
        await session.execute(
            text(
                """
                INSERT INTO languages (code, name)
                VALUES (:code, :name)
                ON CONFLICT (code) DO UPDATE SET name = :name
                """
            ),
            {"code": code, "name": name},
        )

    await session.commit()
    print(f"  Inserted {len(all_languages)} languages")


async def migrate_movies(session: AsyncSession, df: pd.DataFrame):
    """Migrate movie data to PostgreSQL."""
    print("\nMigrating movies...")

    if df.empty:
        print("  No movies to migrate")
        return set(), {}

    # Collect all unique genres
    all_genres = set()
    for genres_str in df.get("genres", pd.Series(dtype=str)).dropna():
        for g in parse_genres(genres_str):
            all_genres.add(g)

    # Insert genres and get their IDs
    print(f"  Inserting {len(all_genres)} genres...")
    genre_ids = {}
    for genre in sorted(all_genres):
        result = await session.execute(
            text(
                """
                INSERT INTO genres (name)
                VALUES (:name)
                ON CONFLICT (name) DO UPDATE SET name = :name
                RETURNING id
                """
            ),
            {"name": genre},
        )
        row = result.fetchone()
        genre_ids[genre] = row[0]
    await session.commit()

    # Insert movies in batches
    total = len(df)
    inserted = 0
    movie_genres_to_insert = []
    credits_to_insert = []

    for start in range(0, total, BATCH_SIZE):
        batch = df.iloc[start : start + BATCH_SIZE]

        for _, row in batch.iterrows():
            movie_id = str(row.get("movie_id", ""))
            if not movie_id:
                continue

            # Get language code
            lang_code = row.get("original_language")
            if pd.isna(lang_code):
                lang_code = None

            # Parse arrays
            keywords = parse_list_field(str(row.get("keywords", "")), "-")
            production_companies = parse_list_field(
                str(row.get("production_companies", "")), "-"
            )

            # Insert movie
            await session.execute(
                text(
                    """
                    INSERT INTO movies (
                        id, title, overview, language_code, release_date,
                        popularity, vote_average, vote_count, runtime,
                        tagline, budget, revenue, keywords, production_companies, poster_url
                    ) VALUES (
                        :id, :title, :overview, :language_code, :release_date,
                        :popularity, :vote_average, :vote_count, :runtime,
                        :tagline, :budget, :revenue, :keywords, :production_companies, :poster_url
                    )
                    ON CONFLICT (id) DO UPDATE SET
                        title = EXCLUDED.title,
                        overview = EXCLUDED.overview,
                        updated_at = CURRENT_TIMESTAMP
                    """
                ),
                {
                    "id": movie_id,
                    "title": str(row.get("title", "Unknown"))[:500],
                    "overview": str(row.get("overview", "")) if pd.notna(row.get("overview")) else None,
                    "language_code": lang_code,
                    "release_date": parse_date(row.get("release_date")),
                    "popularity": safe_float(row.get("popularity")),
                    "vote_average": safe_float(row.get("vote_average")),
                    "vote_count": safe_int(row.get("vote_count")),
                    "runtime": safe_int(row.get("runtime")),
                    "tagline": str(row.get("tagline", ""))[:1000] if pd.notna(row.get("tagline")) else None,
                    "budget": safe_int(row.get("budget")),
                    "revenue": safe_int(row.get("revenue")),
                    "keywords": keywords if keywords else None,
                    "production_companies": production_companies if production_companies else None,
                    "poster_url": None,  # We don't have poster URLs in CSV
                },
            )

            # Collect genre associations
            movie_genres = parse_genres(str(row.get("genres", "")))
            for genre in movie_genres:
                if genre in genre_ids:
                    movie_genres_to_insert.append(
                        {"movie_id": movie_id, "genre_id": genre_ids[genre]}
                    )

            # Collect credits
            credits_str = str(row.get("credits", ""))
            credits = parse_list_field(credits_str, "-")
            for i, name in enumerate(credits[:10]):  # Limit to 10 cast members
                credits_to_insert.append(
                    {
                        "movie_id": movie_id,
                        "person_name": name[:200],
                        "role": "Cast",
                        "credit_order": i,
                    }
                )

            inserted += 1

        await session.commit()
        print(f"  Inserted {inserted}/{total} movies...")

    # Insert movie-genre associations
    print(f"  Inserting {len(movie_genres_to_insert)} movie-genre associations...")
    for mg in movie_genres_to_insert:
        await session.execute(
            text(
                """
                INSERT INTO movie_genres (movie_id, genre_id)
                VALUES (:movie_id, :genre_id)
                ON CONFLICT DO NOTHING
                """
            ),
            mg,
        )
    await session.commit()

    # Insert credits
    print(f"  Inserting {len(credits_to_insert)} movie credits...")
    for credit in credits_to_insert:
        await session.execute(
            text(
                """
                INSERT INTO movie_credits (movie_id, person_name, role, credit_order)
                VALUES (:movie_id, :person_name, :role, :credit_order)
                ON CONFLICT DO NOTHING
                """
            ),
            credit,
        )
    await session.commit()

    print(f"  Migration complete: {inserted} movies")
    return all_genres, genre_ids


async def migrate_users(session: AsyncSession):
    """Migrate user data from SQLite to PostgreSQL."""
    print("\nMigrating user data from SQLite...")

    if not DATABASE_PATH.exists():
        print("  No SQLite database found, skipping user migration")
        return {}

    # Connect to SQLite
    sqlite_conn = sqlite3.connect(DATABASE_PATH)
    sqlite_conn.row_factory = sqlite3.Row

    # Migrate users
    cursor = sqlite_conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    user_id_map = {}  # old_id -> new_id

    print(f"  Migrating {len(users)} users...")
    for user in users:
        result = await session.execute(
            text(
                """
                INSERT INTO users (username, email, password_hash, created_at)
                VALUES (:username, :email, :password_hash, :created_at)
                ON CONFLICT (username) DO UPDATE SET
                    email = EXCLUDED.email
                RETURNING id
                """
            ),
            {
                "username": user["username"],
                "email": user["email"],
                "password_hash": user["password_hash"],
                "created_at": user["created_at"],
            },
        )
        row = result.fetchone()
        user_id_map[user["id"]] = row[0]

    await session.commit()

    # Migrate user favorites
    cursor.execute("SELECT * FROM user_favorites")
    favorites = cursor.fetchall()
    print(f"  Migrating {len(favorites)} favorites...")
    for fav in favorites:
        if fav["user_id"] in user_id_map:
            await session.execute(
                text(
                    """
                    INSERT INTO user_favorites (user_id, movie_id, added_at)
                    VALUES (:user_id, :movie_id, :added_at)
                    ON CONFLICT DO NOTHING
                    """
                ),
                {
                    "user_id": user_id_map[fav["user_id"]],
                    "movie_id": fav["movie_id"],
                    "added_at": fav["added_at"],
                },
            )
    await session.commit()

    # Migrate user ratings
    cursor.execute("SELECT * FROM user_ratings")
    ratings = cursor.fetchall()
    print(f"  Migrating {len(ratings)} ratings...")
    for rating in ratings:
        if rating["user_id"] in user_id_map:
            await session.execute(
                text(
                    """
                    INSERT INTO user_ratings (user_id, movie_id, rating, created_at, updated_at)
                    VALUES (:user_id, :movie_id, :rating, :created_at, :updated_at)
                    ON CONFLICT DO NOTHING
                    """
                ),
                {
                    "user_id": user_id_map[rating["user_id"]],
                    "movie_id": rating["movie_id"],
                    "rating": rating["rating"],
                    "created_at": rating["created_at"],
                    "updated_at": rating["updated_at"],
                },
            )
    await session.commit()

    # Migrate user watchlist
    cursor.execute("SELECT * FROM user_watchlist")
    watchlist = cursor.fetchall()
    print(f"  Migrating {len(watchlist)} watchlist items...")
    for item in watchlist:
        if item["user_id"] in user_id_map:
            await session.execute(
                text(
                    """
                    INSERT INTO user_watchlist (user_id, movie_id, added_at)
                    VALUES (:user_id, :movie_id, :added_at)
                    ON CONFLICT DO NOTHING
                    """
                ),
                {
                    "user_id": user_id_map[item["user_id"]],
                    "movie_id": item["movie_id"],
                    "added_at": item["added_at"],
                },
            )
    await session.commit()

    # Migrate user comments
    cursor.execute("SELECT * FROM user_comments")
    comments = cursor.fetchall()
    print(f"  Migrating {len(comments)} comments...")
    for comment in comments:
        if comment["user_id"] in user_id_map:
            await session.execute(
                text(
                    """
                    INSERT INTO user_comments (user_id, movie_id, text, is_public, created_at, updated_at)
                    VALUES (:user_id, :movie_id, :text, :is_public, :created_at, :updated_at)
                    """
                ),
                {
                    "user_id": user_id_map[comment["user_id"]],
                    "movie_id": comment["movie_id"],
                    "text": comment["text"],
                    "is_public": bool(comment["is_public"]),
                    "created_at": comment["created_at"],
                    "updated_at": comment["updated_at"],
                },
            )
    await session.commit()

    # Migrate user preferences
    cursor.execute("SELECT * FROM user_preferences")
    preferences = cursor.fetchall()
    print(f"  Migrating {len(preferences)} preferences...")
    for pref in preferences:
        if pref["user_id"] in user_id_map:
            await session.execute(
                text(
                    """
                    INSERT INTO user_preferences (user_id, preference_key, preference_value, updated_at)
                    VALUES (:user_id, :preference_key, :preference_value, :updated_at)
                    ON CONFLICT DO NOTHING
                    """
                ),
                {
                    "user_id": user_id_map[pref["user_id"]],
                    "preference_key": pref["preference_key"],
                    "preference_value": pref["preference_value"],
                    "updated_at": pref["updated_at"],
                },
            )
    await session.commit()

    sqlite_conn.close()
    print(f"  User migration complete")
    return user_id_map


async def verify_migration(session: AsyncSession):
    """Verify migration was successful."""
    print("\nVerifying migration...")

    result = await session.execute(text("SELECT COUNT(*) FROM movies"))
    movie_count = result.scalar()
    print(f"  Movies: {movie_count}")

    result = await session.execute(text("SELECT COUNT(*) FROM genres"))
    genre_count = result.scalar()
    print(f"  Genres: {genre_count}")

    result = await session.execute(text("SELECT COUNT(*) FROM languages"))
    language_count = result.scalar()
    print(f"  Languages: {language_count}")

    result = await session.execute(text("SELECT COUNT(*) FROM movie_genres"))
    mg_count = result.scalar()
    print(f"  Movie-Genre associations: {mg_count}")

    result = await session.execute(text("SELECT COUNT(*) FROM movie_credits"))
    credits_count = result.scalar()
    print(f"  Movie credits: {credits_count}")

    result = await session.execute(text("SELECT COUNT(*) FROM users"))
    user_count = result.scalar()
    print(f"  Users: {user_count}")

    result = await session.execute(text("SELECT COUNT(*) FROM user_favorites"))
    fav_count = result.scalar()
    print(f"  User favorites: {fav_count}")

    result = await session.execute(text("SELECT COUNT(*) FROM user_ratings"))
    rating_count = result.scalar()
    print(f"  User ratings: {rating_count}")


async def main():
    """Run the migration."""
    print("=" * 60)
    print("Movie Recommender Database Migration")
    print("=" * 60)

    # Create async engine
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        try:
            # Load CSV data
            df = load_csv_data()
            if df.empty:
                print("ERROR: No movie data found in CSV files")
                return

            # Run migrations
            await migrate_languages(session, df)
            await migrate_movies(session, df)
            await migrate_users(session)

            # Verify
            await verify_migration(session)

            print("\n" + "=" * 60)
            print("Migration completed successfully!")
            print("=" * 60)

        except Exception as e:
            print(f"\nERROR: Migration failed: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
