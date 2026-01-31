"""Movie data loading and search - ported from Streamlit utils/movie_data.py"""
import pandas as pd
from functools import lru_cache
from api.config import MOVIES_DATASET_PATH, TMDB_DATASET_PATH
from api.models.movie import Movie, MovieDetail, MovieFilters, PersonCredit, Recommendation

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


@lru_cache(maxsize=1)
def load_movie_data() -> pd.DataFrame:
    """Load and combine movie data from CSV files"""
    movies_list = []

    if MOVIES_DATASET_PATH.exists():
        try:
            df1 = pd.read_csv(MOVIES_DATASET_PATH)
            if 'id' in df1.columns and 'title' in df1.columns:
                df1 = df1.rename(columns={'id': 'movie_id'})
                df1['source'] = 'movies_dataset'
                movies_list.append(df1)
        except Exception:
            pass

    if TMDB_DATASET_PATH.exists():
        try:
            df2 = pd.read_csv(TMDB_DATASET_PATH)
            if 'index' in df2.columns:
                df2 = df2.rename(columns={'index': 'movie_id'})
            elif 'id' in df2.columns:
                df2 = df2.rename(columns={'id': 'movie_id'})
            df2['source'] = 'tmdb_dataset'
            movies_list.append(df2)
        except Exception:
            pass

    if not movies_list:
        return pd.DataFrame()

    combined_df = pd.concat(movies_list, ignore_index=True)

    # Standardize columns
    final_df = combined_df.copy()

    # Handle duplicates
    if 'movie_id' in final_df.columns:
        final_df = final_df.drop_duplicates(subset=['movie_id'], keep='first')

    # Fill missing values
    if 'overview' in final_df.columns:
        final_df['overview'] = final_df['overview'].fillna('')
    if 'genres' in final_df.columns:
        final_df['genres'] = final_df['genres'].fillna('')
    if 'title' in final_df.columns:
        final_df['title'] = final_df['title'].fillna('Unknown')

    return final_df


def _extract_year(date_str) -> int | None:
    """Extract year from date string"""
    if pd.isna(date_str):
        return None
    try:
        return pd.to_datetime(date_str, errors='coerce').year
    except Exception:
        return None


def _parse_genres(genres_str: str) -> list[str]:
    """Parse genres string to list"""
    if not genres_str or pd.isna(genres_str):
        return []
    # Handle both "-" and "," as separators
    if '-' in genres_str:
        return [g.strip() for g in genres_str.split('-') if g.strip()]
    elif ',' in genres_str:
        return [g.strip() for g in genres_str.split(',') if g.strip()]
    return [genres_str.strip()] if genres_str.strip() else []


def _parse_credits(credits_str: str, limit: int = 10) -> list[PersonCredit]:
    """Parse credits string to list of PersonCredit objects"""
    if not credits_str or pd.isna(credits_str):
        return []
    # Credits are dash-separated names
    names = [name.strip() for name in credits_str.split('-') if name.strip()]
    # Return up to limit cast members
    return [PersonCredit(name=name, role="Cast") for name in names[:limit]]


def _parse_runtime(runtime_val) -> int | None:
    """Parse runtime value to integer"""
    if pd.isna(runtime_val):
        return None
    try:
        return int(float(runtime_val))
    except (ValueError, TypeError):
        return None


def _row_to_movie(row) -> Movie:
    """Convert DataFrame row to Movie model"""
    genres_raw = row.get('genres', '')
    lang_code = row.get('original_language') if pd.notna(row.get('original_language')) else None
    return Movie(
        id=str(row.get('movie_id', '')),
        title=row.get('title', 'Unknown'),
        overview=row.get('overview', ''),
        genres=_parse_genres(genres_raw),
        releaseYear=_extract_year(row.get('release_date')),
        rating=float(row['vote_average']) if pd.notna(row.get('vote_average')) else None,
        language=lang_code,
        languageName=get_language_name(lang_code) if lang_code else None,
        popularity=float(row['popularity']) if pd.notna(row.get('popularity')) else None,
        posterUrl=None,
    )


def search_movies(
    filters: MovieFilters,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[Movie], int]:
    """Search movies with filters, returns (movies, total_count)"""
    df = load_movie_data()

    if df.empty:
        return [], 0

    # Text search
    if filters.query:
        query_lower = filters.query.lower()
        mask = (
            df['title'].str.lower().str.contains(query_lower, na=False) |
            df.get('overview', pd.Series(dtype=str)).str.lower().str.contains(query_lower, na=False) |
            df.get('genres', pd.Series(dtype=str)).str.lower().str.contains(query_lower, na=False)
        )
        df = df[mask]

    # Genre filter
    if filters.genre:
        genre_mask = df.get('genres', pd.Series(dtype=str)).str.lower().str.contains(
            filters.genre.lower(), na=False
        )
        df = df[genre_mask]

    # Year filters
    if filters.minYear or filters.maxYear:
        if 'release_date' in df.columns:
            df = df.copy()
            df['_year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year
            if filters.minYear:
                df = df[df['_year'] >= filters.minYear]
            if filters.maxYear:
                df = df[df['_year'] <= filters.maxYear]

    # Rating filter
    if filters.minRating and 'vote_average' in df.columns:
        df = df[df['vote_average'] >= filters.minRating]

    # Language filter
    if filters.language and 'original_language' in df.columns:
        df = df[df['original_language'] == filters.language]

    # Sort by relevance then popularity
    if filters.query and 'title' in df.columns:
        df = df.copy()
        df['_title_match'] = df['title'].str.lower().str.contains(filters.query.lower(), na=False).astype(int)
        df = df.sort_values(['_title_match', 'popularity'], ascending=[False, False])
    elif 'popularity' in df.columns:
        df = df.sort_values('popularity', ascending=False)

    total = len(df)

    # Pagination
    df = df.iloc[offset:offset + limit]

    movies = [_row_to_movie(row) for _, row in df.iterrows()]
    return movies, total


def get_movie_by_id(movie_id: str) -> MovieDetail | None:
    """Get movie details by ID"""
    df = load_movie_data()

    if df.empty:
        return None

    movie = df[df['movie_id'].astype(str) == str(movie_id)]

    if movie.empty:
        return None

    row = movie.iloc[0]
    genres_raw = row.get('genres', '')
    credits_raw = row.get('credits', '')
    tagline_raw = row.get('tagline')
    runtime_raw = row.get('runtime')
    lang_code = row.get('original_language') if pd.notna(row.get('original_language')) else None

    # Parse cast from credits column
    cast = _parse_credits(credits_raw, limit=10)

    # Extract tagline
    tagline = str(tagline_raw).strip() if pd.notna(tagline_raw) and str(tagline_raw).strip() else None

    return MovieDetail(
        id=str(row.get('movie_id', '')),
        title=row.get('title', 'Unknown'),
        overview=row.get('overview', ''),
        genres=_parse_genres(genres_raw),
        releaseYear=_extract_year(row.get('release_date')),
        rating=float(row['vote_average']) if pd.notna(row.get('vote_average')) else None,
        language=lang_code,
        languageName=get_language_name(lang_code) if lang_code else None,
        popularity=float(row['popularity']) if pd.notna(row.get('popularity')) else None,
        posterUrl=None,
        tagline=tagline,
        runtime=_parse_runtime(runtime_raw),
        cast=cast,
        crew=[],  # No crew data in CSV
        recommendations=[],
    )


def get_recommendations(movie_id: str, limit: int = 6) -> list[Movie]:
    """Get recommendations for a movie (simple genre-based for now)"""
    movie = get_movie_by_id(movie_id)
    if not movie or not movie.genres:
        return []

    df = load_movie_data()
    if df.empty:
        return []

    # Find movies with similar genres
    primary_genre = movie.genres[0].lower() if movie.genres else None
    if not primary_genre:
        return []

    mask = (
        df.get('genres', pd.Series(dtype=str)).str.lower().str.contains(primary_genre, na=False) &
        (df['movie_id'].astype(str) != str(movie_id))
    )
    similar = df[mask]

    if 'popularity' in similar.columns:
        similar = similar.sort_values('popularity', ascending=False)

    similar = similar.head(limit)
    return [_row_to_movie(row) for _, row in similar.iterrows()]


def get_unique_genres() -> list[str]:
    """Get list of unique genres"""
    df = load_movie_data()
    if df.empty or 'genres' not in df.columns:
        return []

    all_genres = set()
    for genres_str in df['genres'].dropna():
        for g in _parse_genres(genres_str):
            all_genres.add(g)

    return sorted(all_genres)


def get_language_name(code: str) -> str:
    """Convert language code to full name"""
    return LANGUAGE_NAMES.get(code, code.upper() if code else "Unknown")


def get_unique_languages() -> list[dict[str, str]]:
    """Get list of unique languages with code and name"""
    df = load_movie_data()
    if df.empty or 'original_language' not in df.columns:
        return []

    codes = sorted(df['original_language'].dropna().unique().tolist())
    return [{"code": code, "name": get_language_name(code)} for code in codes]
