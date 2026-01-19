import ast
import json
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values


def safe_int(value) -> Optional[int]:
    try:
        if value is None or value == "":
            return None
        return int(float(value))
    except (TypeError, ValueError):
        return None


def safe_float(value) -> Optional[float]:
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def safe_date(value) -> Optional[date]:
    if value is None:
        return None
    if hasattr(value, "date"):
        try:
            return value.date()
        except Exception:
            return None
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return None
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y"):
            try:
                if fmt == "%Y-%m-%d":
                    return date.fromisoformat(value)
                return datetime.strptime(value, fmt).date()
            except Exception:
                continue
    return None


def normalize_title(title: Optional[str]) -> Optional[str]:
    if not title:
        return None
    cleaned = title.lower()
    cleaned = cleaned.replace("(", " ").replace(")", " ")
    cleaned = "".join(ch if ch.isalnum() or ch.isspace() else " " for ch in cleaned)
    cleaned = " ".join(cleaned.split())
    return cleaned or None


def make_natural_key(
    title: Optional[str],
    release_date: Optional[date],
    language: Optional[str],
) -> Optional[str]:
    normalized = normalize_title(title)
    date_part = release_date.isoformat() if release_date else ""
    lang_part = (language or "").strip().lower()
    if not normalized and not date_part and not lang_part:
        return None
    return f"{normalized or ''}|{date_part}|{lang_part}"


def _is_nan(value: Any) -> bool:
    try:
        return pd.isna(value)
    except Exception:
        return False


def safe_text(value: Any) -> Optional[str]:
    if value is None or _is_nan(value):
        return None
    text = str(value).strip()
    return text or None


def _parse_maybe_json(value: Any) -> Any:
    if value is None or _is_nan(value):
        return None
    if isinstance(value, (list, dict)):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            try:
                return ast.literal_eval(text)
            except (SyntaxError, ValueError):
                return None
    return None


def _parse_list_field(value: Any) -> List[Any]:
    parsed = _parse_maybe_json(value)
    if parsed is None:
        return []
    if isinstance(parsed, list):
        return parsed
    if isinstance(parsed, dict):
        return [parsed]
    return []


def _parse_delimited_list(value: Any) -> List[Any]:
    parsed = _parse_maybe_json(value)
    if parsed is not None:
        if isinstance(parsed, list):
            return parsed
        if isinstance(parsed, dict):
            return [parsed]
        return []
    if isinstance(value, str):
        parts = [part.strip() for part in value.split("-")]
        return [part for part in parts if part]
    return []


def load_dataset1(path: str, limit: Optional[int] = None) -> List[Dict[str, Any]]:
    df = pd.read_csv(path)
    if limit:
        df = df.head(limit)
    records = []
    for _, row in df.iterrows():
        records.append(
            {
                "dataset1_index": safe_int(row.get("index")),
                "tmdb_id": safe_int(row.get("id")),
                "title": safe_text(row.get("title")),
                "original_language": safe_text(row.get("original_language")),
                "release_date": safe_date(row.get("release_date")),
                "overview": safe_text(row.get("overview")),
                "popularity": safe_float(row.get("popularity")),
                "vote_average": safe_float(row.get("vote_average")),
                "vote_count": safe_int(row.get("vote_count")),
                "genres": _parse_delimited_list(row.get("genres")),
                "production_companies": _parse_delimited_list(row.get("production_companies")),
                "keywords": _parse_delimited_list(row.get("keywords")),
                "credits": _parse_delimited_list(row.get("credits")),
                "recommendations": _parse_delimited_list(row.get("recommendations")),
                "budget": safe_int(row.get("budget")),
                "revenue": safe_int(row.get("revenue")),
                "runtime": safe_int(row.get("runtime")),
                "tagline": safe_text(row.get("tagline")),
            }
        )
    return records


def load_dataset2(path: str, limit: Optional[int] = None) -> List[Dict[str, Any]]:
    source = Path(path)
    records: List[Dict[str, Any]] = []

    if source.suffix.lower() == ".json":
        with source.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        items = payload if isinstance(payload, list) else payload.get("results", [])
        if limit:
            items = items[:limit]
        raw_records = items
    else:
        df = pd.read_csv(path)
        if limit:
            df = df.head(limit)
        raw_records = df.to_dict(orient="records")

    for row in raw_records:
        records.append(
            {
                "dataset2_index": safe_int(row.get("index")),
                "tmdb_id": safe_int(row.get("id")),
                "title": safe_text(row.get("title")),
                "genres": _parse_list_field(row.get("genres")),
                "original_language": safe_text(row.get("original_language")),
                "overview": safe_text(row.get("overview")),
                "popularity": safe_float(row.get("popularity")),
                "production_companies": _parse_list_field(row.get("production_companies")),
                "release_date": safe_date(row.get("release_date")),
                "budget": safe_int(row.get("budget")),
                "revenue": safe_int(row.get("revenue")),
                "runtime": safe_int(row.get("runtime")),
                "tagline": safe_text(row.get("tagline")),
                "vote_average": safe_float(row.get("vote_average")),
                "vote_count": safe_int(row.get("vote_count")),
                "credits": _parse_maybe_json(row.get("credits")) or {},
                "keywords": _parse_list_field(row.get("keywords")),
                "recommendations": _parse_list_field(row.get("recommendations")),
            }
        )
    return records


def _batch(rows: Sequence[Any], size: int = 500) -> Iterable[Sequence[Any]]:
    for i in range(0, len(rows), size):
        yield rows[i : i + size]


def _load_existing_maps(cur) -> Tuple[Dict[int, int], Dict[str, int]]:
    tmdb_id_map: Dict[int, int] = {}
    natural_key_map: Dict[str, int] = {}
    cur.execute("SELECT id, tmdb_id, natural_key FROM movies")
    for movie_id, tmdb_id, natural_key in cur.fetchall():
        if tmdb_id is not None:
            tmdb_id_map[int(tmdb_id)] = movie_id
        if natural_key:
            natural_key_map[natural_key] = movie_id
    return tmdb_id_map, natural_key_map


def _fallback_title(title: Optional[str], tmdb_id: Optional[int]) -> str:
    if title and str(title).strip():
        return str(title).strip()
    if tmdb_id:
        return f"Unknown {tmdb_id}"
    return "Unknown"


def _upsert_dataset2_movies(
    cur,
    dataset2: List[Dict[str, Any]],
    tmdb_id_map: Dict[int, int],
    natural_key_map: Dict[str, int],
    logger,
) -> None:
    rows: List[Tuple[Any, ...]] = []
    for record in dataset2:
        tmdb_id = record.get("tmdb_id")
        if tmdb_id is None:
            continue
        title = _fallback_title(record.get("title"), tmdb_id)
        natural_key = make_natural_key(
            title, record.get("release_date"), record.get("original_language")
        )
        if natural_key and natural_key in natural_key_map:
            existing_movie_id = natural_key_map[natural_key]
            if existing_movie_id != tmdb_id_map.get(int(tmdb_id), existing_movie_id):
                logger.warning(
                    "Natural key collision for tmdb_id %s against movie_id %s",
                    tmdb_id,
                    existing_movie_id,
                )
            cur.execute(
                """
                UPDATE movies SET
                    tmdb_id = %s,
                    title = COALESCE(movies.title, %s),
                    original_language = COALESCE(movies.original_language, %s),
                    release_date = COALESCE(movies.release_date, %s),
                    overview = COALESCE(movies.overview, %s),
                    tagline = COALESCE(movies.tagline, %s),
                    runtime = COALESCE(movies.runtime, %s),
                    budget = COALESCE(movies.budget, %s),
                    revenue = COALESCE(movies.revenue, %s),
                    popularity = COALESCE(movies.popularity, %s),
                    vote_average = COALESCE(movies.vote_average, %s),
                    vote_count = COALESCE(movies.vote_count, %s),
                    normalized_title = COALESCE(movies.normalized_title, %s),
                    natural_key = COALESCE(movies.natural_key, %s)
                WHERE id = %s AND tmdb_id IS NULL
                """,
                (
                    tmdb_id,
                    title,
                    record.get("original_language"),
                    record.get("release_date"),
                    record.get("overview"),
                    record.get("tagline"),
                    record.get("runtime"),
                    record.get("budget"),
                    record.get("revenue"),
                    record.get("popularity"),
                    record.get("vote_average"),
                    record.get("vote_count"),
                    normalize_title(title),
                    natural_key,
                    existing_movie_id,
                ),
            )
            if cur.rowcount:
                tmdb_id_map[int(tmdb_id)] = existing_movie_id
                continue
        rows.append(
            (
                tmdb_id,
                title,
                record.get("original_language"),
                record.get("release_date"),
                record.get("overview"),
                record.get("tagline"),
                record.get("runtime"),
                record.get("budget"),
                record.get("revenue"),
                record.get("popularity"),
                record.get("vote_average"),
                record.get("vote_count"),
                normalize_title(title),
                natural_key,
            )
        )

    if not rows:
        return
    deduped: Dict[int, Tuple[Any, ...]] = {}
    for row in rows:
        tmdb_id_value = row[0]
        if tmdb_id_value is None:
            continue
        deduped[int(tmdb_id_value)] = row
    rows = list(deduped.values())
    if not rows:
        return

    sql = (
        "INSERT INTO movies (tmdb_id, title, original_language, release_date, overview, "
        "tagline, runtime, budget, revenue, popularity, vote_average, vote_count, "
        "normalized_title, natural_key) VALUES %s "
        "ON CONFLICT (tmdb_id) DO UPDATE SET "
        "title = COALESCE(EXCLUDED.title, movies.title), "
        "original_language = COALESCE(EXCLUDED.original_language, movies.original_language), "
        "release_date = COALESCE(EXCLUDED.release_date, movies.release_date), "
        "overview = COALESCE(EXCLUDED.overview, movies.overview), "
        "tagline = COALESCE(EXCLUDED.tagline, movies.tagline), "
        "runtime = COALESCE(EXCLUDED.runtime, movies.runtime), "
        "budget = COALESCE(EXCLUDED.budget, movies.budget), "
        "revenue = COALESCE(EXCLUDED.revenue, movies.revenue), "
        "popularity = COALESCE(EXCLUDED.popularity, movies.popularity), "
        "vote_average = COALESCE(EXCLUDED.vote_average, movies.vote_average), "
        "vote_count = COALESCE(EXCLUDED.vote_count, movies.vote_count), "
        "normalized_title = COALESCE(EXCLUDED.normalized_title, movies.normalized_title), "
        "natural_key = COALESCE(EXCLUDED.natural_key, movies.natural_key) "
        "RETURNING id, tmdb_id, natural_key"
    )
    for batch in _batch(rows):
        execute_values(cur, sql, batch)
        for movie_id, tmdb_id, natural_key in cur.fetchall():
            tmdb_id_map[int(tmdb_id)] = movie_id
            if natural_key:
                natural_key_map[natural_key] = movie_id


def _upsert_dataset1_movies(
    cur,
    dataset1: List[Dict[str, Any]],
    natural_key_map: Dict[str, int],
    logger,
) -> None:
    seen_natural_keys: Dict[str, str] = {}
    for record in dataset1:
        title = _fallback_title(record.get("title"), None)
        natural_key = make_natural_key(
            title, record.get("release_date"), record.get("original_language")
        )
        if natural_key:
            seen_title = seen_natural_keys.get(natural_key)
            if seen_title and seen_title != title:
                logger.warning(
                    "Natural key collision for dataset1 rows: %s vs %s",
                    seen_title,
                    title,
                )
            else:
                seen_natural_keys[natural_key] = title
        movie_id = natural_key_map.get(natural_key)

        if movie_id:
            cur.execute(
                """
                UPDATE movies SET
                    title = COALESCE(movies.title, %s),
                    original_language = COALESCE(movies.original_language, %s),
                    release_date = COALESCE(movies.release_date, %s),
                    overview = COALESCE(movies.overview, %s),
                    popularity = COALESCE(movies.popularity, %s),
                    vote_average = COALESCE(movies.vote_average, %s),
                    vote_count = COALESCE(movies.vote_count, %s),
                    normalized_title = COALESCE(movies.normalized_title, %s),
                    natural_key = COALESCE(movies.natural_key, %s)
                WHERE id = %s
                """,
                (
                    title,
                    record.get("original_language"),
                    record.get("release_date"),
                    record.get("overview"),
                    record.get("popularity"),
                    record.get("vote_average"),
                    record.get("vote_count"),
                    normalize_title(title),
                    natural_key,
                    movie_id,
                ),
            )
            continue

        cur.execute(
            """
            INSERT INTO movies (
                tmdb_id, title, original_language, release_date, overview, popularity,
                vote_average, vote_count, normalized_title, natural_key
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                None,
                title,
                record.get("original_language"),
                record.get("release_date"),
                record.get("overview"),
                record.get("popularity"),
                record.get("vote_average"),
                record.get("vote_count"),
                normalize_title(title),
                natural_key,
            ),
        )
        movie_id = cur.fetchone()[0]
        if natural_key:
            natural_key_map[natural_key] = movie_id


def _upsert_source_map(
    cur,
    dataset1: List[Dict[str, Any]],
    dataset2: List[Dict[str, Any]],
    tmdb_id_map: Dict[int, int],
    natural_key_map: Dict[str, int],
) -> None:
    source_rows: List[Tuple[str, str, int]] = []
    for record in dataset2:
        tmdb_id = record.get("tmdb_id")
        if tmdb_id is not None:
            movie_id = tmdb_id_map.get(int(tmdb_id))
            if movie_id:
                source_rows.append(("dataset2", str(tmdb_id), movie_id))
            continue

        dataset2_index = record.get("dataset2_index")
        if dataset2_index is None:
            continue
        title = _fallback_title(record.get("title"), None)
        natural_key = make_natural_key(
            title, record.get("release_date"), record.get("original_language")
        )
        movie_id = natural_key_map.get(natural_key)
        if movie_id:
            source_rows.append(("dataset2", str(dataset2_index), movie_id))

    for record in dataset1:
        tmdb_id = record.get("tmdb_id")
        if tmdb_id is not None:
            movie_id = tmdb_id_map.get(int(tmdb_id))
            if movie_id:
                source_rows.append(("dataset1", str(tmdb_id), movie_id))
            continue

        dataset1_index = record.get("dataset1_index")
        if dataset1_index is None:
            continue
        title = _fallback_title(record.get("title"), None)
        natural_key = make_natural_key(
            title, record.get("release_date"), record.get("original_language")
        )
        movie_id = natural_key_map.get(natural_key)
        if movie_id:
            source_rows.append(("dataset1", str(dataset1_index), movie_id))

    if source_rows:
        execute_values(
            cur,
            "INSERT INTO movie_source_map (source, source_key, movie_id) VALUES %s "
            "ON CONFLICT (source, source_key) DO NOTHING",
            source_rows,
        )


def _extract_names(items: Iterable[Any], key: str = "name") -> List[str]:
    names: List[str] = []
    for item in items or []:
        if item is None:
            continue
        if isinstance(item, str):
            name = item.strip()
        elif isinstance(item, dict):
            name = str(item.get(key) or item.get("name") or item.get("keyword") or "").strip()
        else:
            name = str(item).strip()
        if name:
            names.append(name)
    return names


def _upsert_dimension(
    cur,
    table: str,
    column: str,
    values: Iterable[str],
) -> Dict[str, int]:
    unique_values = sorted({value for value in values if value})
    if not unique_values:
        return {}
    execute_values(
        cur,
        f"INSERT INTO {table} ({column}) VALUES %s ON CONFLICT ({column}) DO NOTHING",
        [(value,) for value in unique_values],
    )
    cur.execute(
        f"SELECT id, {column} FROM {table} WHERE {column} = ANY(%s)",
        (unique_values,),
    )
    return {row[1]: row[0] for row in cur.fetchall()}


def _resolve_movie_id(
    record: Dict[str, Any],
    tmdb_id_map: Dict[int, int],
    natural_key_map: Dict[str, int],
) -> Optional[int]:
    tmdb_id = record.get("tmdb_id")
    if tmdb_id is not None:
        return tmdb_id_map.get(int(tmdb_id))
    title = _fallback_title(record.get("title"), None)
    natural_key = make_natural_key(
        title, record.get("release_date"), record.get("original_language")
    )
    if not natural_key:
        return None
    return natural_key_map.get(natural_key)


def _populate_dimensions(
    cur,
    records: List[Dict[str, Any]],
    tmdb_id_map: Dict[int, int],
    natural_key_map: Dict[str, int],
) -> None:
    all_genres: List[str] = []
    all_companies: List[str] = []
    all_keywords: List[str] = []

    for record in records:
        all_genres.extend(_extract_names(record.get("genres"), "name"))
        all_companies.extend(_extract_names(record.get("production_companies"), "name"))
        all_keywords.extend(_extract_names(record.get("keywords"), "name"))

    genre_map = _upsert_dimension(cur, "genres", "name", all_genres)
    company_map = _upsert_dimension(cur, "production_companies", "name", all_companies)
    keyword_map = _upsert_dimension(cur, "keywords", "keyword", all_keywords)

    genre_rows: List[Tuple[int, int]] = []
    company_rows: List[Tuple[int, int]] = []
    keyword_rows: List[Tuple[int, int]] = []

    for record in records:
        movie_id = _resolve_movie_id(record, tmdb_id_map, natural_key_map)
        if not movie_id:
            continue

        for name in _extract_names(record.get("genres"), "name"):
            genre_id = genre_map.get(name)
            if genre_id:
                genre_rows.append((movie_id, genre_id))

        for name in _extract_names(record.get("production_companies"), "name"):
            company_id = company_map.get(name)
            if company_id:
                company_rows.append((movie_id, company_id))

        for name in _extract_names(record.get("keywords"), "name"):
            keyword_id = keyword_map.get(name)
            if keyword_id:
                keyword_rows.append((movie_id, keyword_id))

    if genre_rows:
        execute_values(
            cur,
            "INSERT INTO movie_genres (movie_id, genre_id) VALUES %s ON CONFLICT DO NOTHING",
            genre_rows,
        )
    if company_rows:
        execute_values(
            cur,
            "INSERT INTO movie_production_companies (movie_id, company_id) VALUES %s "
            "ON CONFLICT DO NOTHING",
            company_rows,
        )
    if keyword_rows:
        execute_values(
            cur,
            "INSERT INTO movie_keywords (movie_id, keyword_id) VALUES %s ON CONFLICT DO NOTHING",
            keyword_rows,
        )


def _populate_credits(
    cur,
    records: List[Dict[str, Any]],
    tmdb_id_map: Dict[int, int],
    natural_key_map: Dict[str, int],
) -> None:
    all_people: List[str] = []
    cast_rows: List[Tuple[int, int, Optional[str], Optional[int], Optional[str]]] = []
    crew_rows: List[Tuple[int, int, Optional[str], Optional[str], Optional[str]]] = []

    for record in records:
        credits = record.get("credits") or {}
        if isinstance(credits, list):
            cast_list = credits
            crew_list = []
        else:
            cast_list = credits.get("cast") or []
            crew_list = credits.get("crew") or []
        all_people.extend(_extract_names(cast_list, "name"))
        all_people.extend(_extract_names(crew_list, "name"))

    people_map = _upsert_dimension(cur, "people", "name", all_people)

    for record in records:
        movie_id = _resolve_movie_id(record, tmdb_id_map, natural_key_map)
        if not movie_id:
            continue

        credits = record.get("credits") or {}
        if isinstance(credits, list):
            cast_iter = credits
            crew_iter = []
        else:
            cast_iter = credits.get("cast") or []
            crew_iter = credits.get("crew") or []

        for cast in cast_iter:
            if isinstance(cast, dict):
                name = cast.get("name")
                character = cast.get("character")
                cast_order = cast.get("order")
                credit_id = cast.get("credit_id")
            else:
                name = cast if isinstance(cast, str) else None
                character = None
                cast_order = None
                credit_id = None
            if not name:
                continue
            person_id = people_map.get(name)
            if not person_id:
                continue
            cast_rows.append((movie_id, person_id, character, cast_order, credit_id))

        for crew in crew_iter:
            if isinstance(crew, dict):
                name = crew.get("name")
                department = crew.get("department")
                job = crew.get("job")
                credit_id = crew.get("credit_id")
            else:
                name = crew if isinstance(crew, str) else None
                department = None
                job = None
                credit_id = None
            if not name:
                continue
            person_id = people_map.get(name)
            if not person_id:
                continue
            crew_rows.append((movie_id, person_id, department, job, credit_id))

    if cast_rows:
        execute_values(
            cur,
            "INSERT INTO movie_cast (movie_id, person_id, character_name, cast_order, credit_id) "
            "VALUES %s ON CONFLICT DO NOTHING",
            cast_rows,
        )
    if crew_rows:
        execute_values(
            cur,
            "INSERT INTO movie_crew (movie_id, person_id, department, job, credit_id) "
            "VALUES %s ON CONFLICT DO NOTHING",
            crew_rows,
        )


def _extract_recommendation_ids(items: Iterable[Any]) -> List[int]:
    ids: List[int] = []
    for item in items or []:
        if item is None:
            continue
        rec_id = item.get("id") if isinstance(item, dict) else item
        try:
            if rec_id is not None:
                ids.append(int(rec_id))
        except (TypeError, ValueError):
            continue
    return ids


def _populate_recommendations(
    cur,
    records: List[Dict[str, Any]],
    tmdb_id_map: Dict[int, int],
    natural_key_map: Dict[str, int],
) -> None:
    rows: List[Tuple[int, int, int]] = []
    for record in records:
        movie_id = _resolve_movie_id(record, tmdb_id_map, natural_key_map)
        if not movie_id:
            continue
        rec_ids = _extract_recommendation_ids(record.get("recommendations"))
        for rank, rec_tmdb_id in enumerate(rec_ids, start=1):
            rec_movie_id = tmdb_id_map.get(int(rec_tmdb_id))
            if not rec_movie_id:
                continue
            rows.append((movie_id, rec_movie_id, rank))

    if rows:
        execute_values(
            cur,
            "INSERT INTO movie_recommendations (movie_id, recommended_movie_id, rank) "
            "VALUES %s ON CONFLICT DO NOTHING",
            rows,
        )


def _run_validations(cur, logger) -> None:
    failures: List[str] = []

    cur.execute(
        """
        SELECT tmdb_id, COUNT(*)
        FROM movies
        WHERE tmdb_id IS NOT NULL
        GROUP BY tmdb_id
        HAVING COUNT(*) > 1
        """
    )
    if cur.fetchall():
        failures.append("Duplicate tmdb_id detected in movies")

    cur.execute(
        """
        SELECT COUNT(*)
        FROM movie_genres mg
        LEFT JOIN movies m ON m.id = mg.movie_id
        WHERE m.id IS NULL
        """
    )
    if cur.fetchone()[0] != 0:
        failures.append("Orphan rows in movie_genres")

    cur.execute(
        """
        SELECT COUNT(*)
        FROM movie_keywords mk
        LEFT JOIN movies m ON m.id = mk.movie_id
        WHERE m.id IS NULL
        """
    )
    if cur.fetchone()[0] != 0:
        failures.append("Orphan rows in movie_keywords")

    cur.execute(
        """
        SELECT COUNT(*)
        FROM movie_production_companies mp
        LEFT JOIN movies m ON m.id = mp.movie_id
        WHERE m.id IS NULL
        """
    )
    if cur.fetchone()[0] != 0:
        failures.append("Orphan rows in movie_production_companies")

    cur.execute(
        """
        SELECT COUNT(*)
        FROM movie_recommendations mr
        LEFT JOIN movies m ON m.id = mr.movie_id
        WHERE m.id IS NULL
        """
    )
    if cur.fetchone()[0] != 0:
        failures.append("Orphan rows in movie_recommendations")

    cur.execute("SELECT COUNT(*) FROM movies")
    movies_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM genres")
    genres_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM keywords")
    keywords_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM people")
    people_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM movie_recommendations")
    rec_count = cur.fetchone()[0]

    logger.info(
        "Row counts movies=%s genres=%s keywords=%s people=%s recs=%s",
        movies_count,
        genres_count,
        keywords_count,
        people_count,
        rec_count,
    )

    if failures:
        for failure in failures:
            logger.error(failure)
        raise RuntimeError("Validation failed")


def run_pipeline(
    dsn: str,
    dataset1_path: Optional[str],
    dataset2_path: Optional[str],
    limit: Optional[int],
    logger,
) -> None:
    dataset1 = load_dataset1(dataset1_path, limit=limit) if dataset1_path else []
    dataset2 = load_dataset2(dataset2_path, limit=limit) if dataset2_path else []

    dataset1_with_tmdb = [record for record in dataset1 if record.get("tmdb_id") is not None]
    dataset1_without_tmdb = [record for record in dataset1 if record.get("tmdb_id") is None]
    dataset2_with_tmdb = [record for record in dataset2 if record.get("tmdb_id") is not None]
    dataset2_without_tmdb = [record for record in dataset2 if record.get("tmdb_id") is None]
    all_records = dataset1 + dataset2
    simple_records = dataset1_without_tmdb + dataset2_without_tmdb

    with psycopg2.connect(dsn) as conn:
        with conn.cursor() as cur:
            tmdb_id_map, natural_key_map = _load_existing_maps(cur)

            if dataset1_with_tmdb:
                _upsert_dataset2_movies(
                    cur, dataset1_with_tmdb, tmdb_id_map, natural_key_map, logger
                )
            if dataset2_with_tmdb:
                _upsert_dataset2_movies(cur, dataset2_with_tmdb, tmdb_id_map, natural_key_map, logger)
            if simple_records:
                _upsert_dataset1_movies(cur, simple_records, natural_key_map, logger)

            _upsert_source_map(cur, dataset1, dataset2, tmdb_id_map, natural_key_map)

            if all_records:
                _populate_dimensions(cur, all_records, tmdb_id_map, natural_key_map)
                _populate_credits(cur, all_records, tmdb_id_map, natural_key_map)
                _populate_recommendations(cur, all_records, tmdb_id_map, natural_key_map)

            _run_validations(cur, logger)
