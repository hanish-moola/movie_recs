"""Movie data service using PostgreSQL."""
import asyncio
import logging
from typing import Optional

from sqlalchemy import func, select, and_, or_, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.cache import cache_service
from api.db.models import (
    Movie as MovieModel,
    Genre,
    Language as LanguageModel,
    MovieCredit,
    MovieGenre,
    UserRating,
    UserComment,
    UserWatchlist,
)
from api.models.movie import (
    Movie,
    MovieDetail,
    MovieFilters,
    PersonCredit,
    Language,
)

# ISO 639-1 language code to full name mapping
LANGUAGE_NAMES: dict[str, str] = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
    "ja": "Japanese",
    "ko": "Korean",
    "zh": "Chinese",
    "hi": "Hindi",
    "ar": "Arabic",
    "nl": "Dutch",
    "sv": "Swedish",
    "no": "Norwegian",
    "da": "Danish",
    "fi": "Finnish",
    "pl": "Polish",
    "tr": "Turkish",
    "el": "Greek",
    "he": "Hebrew",
    "th": "Thai",
    "vi": "Vietnamese",
    "id": "Indonesian",
    "ms": "Malay",
    "tl": "Tagalog",
    "uk": "Ukrainian",
    "cs": "Czech",
    "hu": "Hungarian",
    "ro": "Romanian",
    "bg": "Bulgarian",
    "hr": "Croatian",
    "sk": "Slovak",
    "sl": "Slovenian",
    "sr": "Serbian",
    "lt": "Lithuanian",
    "lv": "Latvian",
    "et": "Estonian",
    "fa": "Persian",
    "bn": "Bengali",
    "ta": "Tamil",
    "te": "Telugu",
    "ml": "Malayalam",
    "kn": "Kannada",
    "mr": "Marathi",
    "gu": "Gujarati",
    "pa": "Punjabi",
    "ur": "Urdu",
    "ne": "Nepali",
    "si": "Sinhala",
    "km": "Khmer",
    "lo": "Lao",
    "my": "Burmese",
    "ka": "Georgian",
    "am": "Amharic",
    "sw": "Swahili",
    "zu": "Zulu",
    "af": "Afrikaans",
    "is": "Icelandic",
    "ga": "Irish",
    "cy": "Welsh",
    "eu": "Basque",
    "ca": "Catalan",
    "gl": "Galician",
    "mt": "Maltese",
    "lb": "Luxembourgish",
    "mk": "Macedonian",
    "sq": "Albanian",
    "bs": "Bosnian",
    "az": "Azerbaijani",
    "kk": "Kazakh",
    "uz": "Uzbek",
    "ky": "Kyrgyz",
    "tg": "Tajik",
    "tk": "Turkmen",
    "mn": "Mongolian",
    "ps": "Pashto",
    "ku": "Kurdish",
    "hy": "Armenian",
    "yi": "Yiddish",
    "la": "Latin",
    "eo": "Esperanto",
    "jv": "Javanese",
    "su": "Sundanese",
    "cn": "Cantonese",
    "xx": "No Language",
    "ab": "Abkhazian",
    "aa": "Afar",
    "ak": "Akan",
    "an": "Aragonese",
    "as": "Assamese",
    "av": "Avaric",
    "ay": "Aymara",
    "bm": "Bambara",
    "ba": "Bashkir",
    "bi": "Bislama",
    "br": "Breton",
    "ch": "Chamorro",
    "ce": "Chechen",
    "ny": "Chichewa",
    "cv": "Chuvash",
    "kw": "Cornish",
    "co": "Corsican",
    "cr": "Cree",
    "dv": "Divehi",
    "dz": "Dzongkha",
    "ee": "Ewe",
    "fo": "Faroese",
    "fj": "Fijian",
    "ff": "Fula",
    "gd": "Scottish Gaelic",
    "gn": "Guarani",
    "ht": "Haitian Creole",
    "ha": "Hausa",
    "hz": "Herero",
    "ho": "Hiri Motu",
    "ig": "Igbo",
    "iu": "Inuktitut",
    "ie": "Interlingue",
    "ia": "Interlingua",
    "ik": "Inupiaq",
    "io": "Ido",
    "ki": "Kikuyu",
    "rw": "Kinyarwanda",
    "kv": "Komi",
    "kg": "Kongo",
    "kj": "Kuanyama",
    "li": "Limburgish",
    "ln": "Lingala",
    "lg": "Ganda",
    "mh": "Marshallese",
    "mi": "Maori",
    "gv": "Manx",
    "na": "Nauru",
    "nv": "Navajo",
    "ng": "Ndonga",
    "nd": "North Ndebele",
    "nr": "South Ndebele",
    "nn": "Norwegian Nynorsk",
    "nb": "Norwegian Bokmal",
    "oc": "Occitan",
    "oj": "Ojibwa",
    "or": "Oriya",
    "om": "Oromo",
    "os": "Ossetian",
    "pi": "Pali",
    "qu": "Quechua",
    "rm": "Romansh",
    "rn": "Rundi",
    "se": "Northern Sami",
    "sm": "Samoan",
    "sg": "Sango",
    "sa": "Sanskrit",
    "sc": "Sardinian",
    "sn": "Shona",
    "sd": "Sindhi",
    "so": "Somali",
    "st": "Southern Sotho",
    "ss": "Swati",
    "tn": "Tswana",
    "to": "Tonga",
    "ts": "Tsonga",
    "tw": "Twi",
    "ty": "Tahitian",
    "ug": "Uighur",
    "ve": "Venda",
    "vo": "Volapuk",
    "wa": "Walloon",
    "wo": "Wolof",
    "xh": "Xhosa",
    "yo": "Yoruba",
    "za": "Zhuang",
}


def get_language_name(code: str | None) -> str:
    """Convert language code to full name."""
    if not code:
        return "Unknown"
    return LANGUAGE_NAMES.get(code, code.upper())


def _model_to_movie(movie: MovieModel, genres: list[str]) -> Movie:
    """Convert SQLAlchemy model to Pydantic model."""
    # Extract year from release_date
    release_year = None
    if movie.release_date:
        release_year = movie.release_date.year

    return Movie(
        id=movie.id,
        title=movie.title,
        overview=movie.overview or "",
        genres=genres,
        releaseYear=release_year,
        rating=float(movie.vote_average) if movie.vote_average else None,
        language=movie.language_code,
        languageName=get_language_name(movie.language_code),
        popularity=float(movie.popularity) if movie.popularity else None,
        posterUrl=movie.poster_url,
    )


async def search_movies(
    db: AsyncSession,
    filters: MovieFilters,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[Movie], int]:
    """Search movies with filters, returns (movies, total_count)."""
    # Build base query
    query = select(MovieModel)
    count_query = select(func.count(MovieModel.id))

    conditions = []

    # Text search using trigram similarity on title
    if filters.query:
        search_term = f"%{filters.query}%"
        conditions.append(
            or_(
                MovieModel.title.ilike(search_term),
                MovieModel.overview.ilike(search_term),
            )
        )

    # Language filter
    if filters.language:
        conditions.append(MovieModel.language_code == filters.language)

    # Year filters (using release_date since release_year is generated)
    if filters.minYear:
        conditions.append(
            func.extract("year", MovieModel.release_date) >= filters.minYear
        )
    if filters.maxYear:
        conditions.append(
            func.extract("year", MovieModel.release_date) <= filters.maxYear
        )

    # Rating filter
    if filters.minRating:
        conditions.append(MovieModel.vote_average >= filters.minRating)

    # Genre filter - requires join
    if filters.genre:
        # Subquery to find movies with the specified genre
        genre_subquery = (
            select(MovieGenre.movie_id)
            .join(Genre, Genre.id == MovieGenre.genre_id)
            .where(Genre.name.ilike(filters.genre))
        )
        conditions.append(MovieModel.id.in_(genre_subquery))

    # Apply conditions
    if conditions:
        query = query.where(and_(*conditions))
        count_query = count_query.where(and_(*conditions))

    # Get total count
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Apply sorting
    if filters.query:
        # Sort by title match first, then popularity
        query = query.order_by(
            # Exact title match gets priority
            func.lower(MovieModel.title).like(filters.query.lower()).desc(),
            MovieModel.popularity.desc().nullslast(),
        )
    else:
        query = query.order_by(MovieModel.popularity.desc().nullslast())

    # Apply pagination
    query = query.offset(offset).limit(limit)

    # Execute query
    result = await db.execute(query)
    movies = result.scalars().all()

    # Fetch genres for all movies
    movie_ids = [m.id for m in movies]
    if movie_ids:
        genres_query = (
            select(MovieGenre.movie_id, Genre.name)
            .join(Genre, Genre.id == MovieGenre.genre_id)
            .where(MovieGenre.movie_id.in_(movie_ids))
        )
        genres_result = await db.execute(genres_query)
        genres_by_movie: dict[str, list[str]] = {}
        for movie_id, genre_name in genres_result:
            if movie_id not in genres_by_movie:
                genres_by_movie[movie_id] = []
            genres_by_movie[movie_id].append(genre_name)
    else:
        genres_by_movie = {}

    # Convert to Pydantic models
    result_movies = [
        _model_to_movie(m, genres_by_movie.get(m.id, [])) for m in movies
    ]

    return result_movies, total


async def get_movie_by_id(
    db: AsyncSession,
    movie_id: str,
    user_id: int | None = None,
) -> MovieDetail | None:
    """Get movie details by ID."""
    # Query movie with credits and genres eager-loaded
    query = (
        select(MovieModel)
        .options(
            selectinload(MovieModel.credits),
            selectinload(MovieModel.genres),
        )
        .where(MovieModel.id == movie_id)
    )
    result = await db.execute(query)
    movie = result.scalar_one_or_none()

    if not movie:
        return None

    # Extract genres from eager-loaded relationship
    genres = [g.name for g in movie.genres]

    # Get cast (credits)
    cast = [
        PersonCredit(name=c.person_name, role=c.role or "Cast")
        for c in sorted(movie.credits, key=lambda x: x.credit_order or 999)[:10]
    ]

    # Extract year
    release_year = None
    if movie.release_date:
        release_year = movie.release_date.year

    # Build queries for parallel execution
    avg_rating_query = select(
        func.avg(UserRating.rating), func.count(UserRating.id)
    ).where(UserRating.movie_id == movie_id)

    comment_count_query = select(func.count(UserComment.id)).where(
        and_(UserComment.movie_id == movie_id, UserComment.is_public == True)
    )

    # Execute queries in parallel
    if user_id:
        # Include user-specific queries when authenticated
        user_rating_query = select(UserRating.rating).where(
            and_(UserRating.user_id == user_id, UserRating.movie_id == movie_id)
        )
        watchlist_query = select(UserWatchlist.id).where(
            and_(UserWatchlist.user_id == user_id, UserWatchlist.movie_id == movie_id)
        )

        avg_result, comment_result, rating_result, watchlist_result = await asyncio.gather(
            db.execute(avg_rating_query),
            db.execute(comment_count_query),
            db.execute(user_rating_query),
            db.execute(watchlist_query),
        )

        rating_row = rating_result.scalar_one_or_none()
        user_rating = rating_row if rating_row else None
        in_watchlist = watchlist_result.scalar_one_or_none() is not None
    else:
        avg_result, comment_result = await asyncio.gather(
            db.execute(avg_rating_query),
            db.execute(comment_count_query),
        )
        user_rating = None
        in_watchlist = None

    # Process aggregate results
    avg_row = avg_result.one_or_none()
    avg_rating = float(avg_row[0]) if avg_row and avg_row[0] else None
    rating_count = (avg_row[1] or 0) if avg_row else 0
    comment_count = comment_result.scalar() or 0

    return MovieDetail(
        id=movie.id,
        title=movie.title,
        overview=movie.overview or "",
        genres=genres,
        releaseYear=release_year,
        rating=float(movie.vote_average) if movie.vote_average else None,
        language=movie.language_code,
        languageName=get_language_name(movie.language_code),
        popularity=float(movie.popularity) if movie.popularity else None,
        posterUrl=movie.poster_url,
        tagline=movie.tagline,
        runtime=movie.runtime,
        cast=cast,
        crew=[],  # No crew data
        recommendations=[],
        user_rating=user_rating,
        in_watchlist=in_watchlist,
        avg_rating=avg_rating,
        rating_count=rating_count,
        comment_count=comment_count,
    )


async def get_recommendations(
    db: AsyncSession,
    movie_id: str,
    limit: int = 6,
) -> list[Movie]:
    """Get recommendations for a movie based on genre similarity (cached 30 min).

    Ranks movies by the number of shared genres, then by popularity.
    """
    # Try cache first
    cached = await cache_service.get_recommendations(movie_id)
    if cached is not None:
        return [Movie(**m) for m in cached]

    # Get the movie's genres
    genres_query = (
        select(Genre.id)
        .join(MovieGenre, MovieGenre.genre_id == Genre.id)
        .where(MovieGenre.movie_id == movie_id)
    )
    genres_result = await db.execute(genres_query)
    genre_ids = [row[0] for row in genres_result]

    if not genre_ids:
        return []

    # Find movies that share genres with the source movie
    # Count matching genres and order by match count, then popularity
    genre_match_count = (
        select(
            MovieGenre.movie_id,
            func.count(MovieGenre.genre_id).label("match_count"),
        )
        .where(
            and_(
                MovieGenre.genre_id.in_(genre_ids),
                MovieGenre.movie_id != movie_id,
            )
        )
        .group_by(MovieGenre.movie_id)
        .subquery()
    )

    similar_query = (
        select(MovieModel)
        .join(genre_match_count, genre_match_count.c.movie_id == MovieModel.id)
        .order_by(
            genre_match_count.c.match_count.desc(),
            MovieModel.popularity.desc().nullslast(),
        )
        .limit(limit)
    )
    result = await db.execute(similar_query)
    movies = result.scalars().unique().all()

    # Fetch genres for recommendations
    movie_ids = [m.id for m in movies]
    if movie_ids:
        rec_genres_query = (
            select(MovieGenre.movie_id, Genre.name)
            .join(Genre, Genre.id == MovieGenre.genre_id)
            .where(MovieGenre.movie_id.in_(movie_ids))
        )
        genres_result = await db.execute(rec_genres_query)
        genres_by_movie: dict[str, list[str]] = {}
        for mid, gname in genres_result:
            if mid not in genres_by_movie:
                genres_by_movie[mid] = []
            genres_by_movie[mid].append(gname)
    else:
        genres_by_movie = {}

    recommendations = [_model_to_movie(m, genres_by_movie.get(m.id, [])) for m in movies]

    # Cache the result
    await cache_service.set_recommendations(
        movie_id,
        [r.model_dump() for r in recommendations]
    )

    return recommendations


async def get_unique_genres(db: AsyncSession) -> list[str]:
    """Get list of unique genres (cached for 1 hour)."""
    # Try cache first
    cached = await cache_service.get_genres()
    if cached is not None:
        return cached

    # Fetch from database
    query = select(Genre.name).order_by(Genre.name)
    result = await db.execute(query)
    genres = [row[0] for row in result]

    # Cache the result
    await cache_service.set_genres(genres)
    return genres


async def get_unique_languages(db: AsyncSession) -> list[Language]:
    """Get list of unique languages with code and name (cached for 1 hour)."""
    # Try cache first
    cached = await cache_service.get_languages()
    if cached is not None:
        return [Language(**lang) for lang in cached]

    # Fetch from database
    query = select(LanguageModel).order_by(LanguageModel.name)
    result = await db.execute(query)
    languages = result.scalars().all()
    language_list = [Language(code=lang.code, name=lang.name) for lang in languages]

    # Cache the result (as dicts for JSON serialization)
    await cache_service.set_languages([l.model_dump() for l in language_list])
    return language_list
