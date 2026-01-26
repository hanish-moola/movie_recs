-- Movie recommender schema
-- Minimal migration runner will apply these in order.

CREATE TABLE IF NOT EXISTS movies (
    id BIGSERIAL PRIMARY KEY,
    tmdb_id BIGINT UNIQUE,
    title TEXT NOT NULL,
    original_language TEXT,
    release_date DATE,
    overview TEXT,
    tagline TEXT,
    runtime INTEGER,
    budget BIGINT,
    revenue BIGINT,
    popularity DOUBLE PRECISION,
    vote_average DOUBLE PRECISION,
    vote_count INTEGER,
    normalized_title TEXT,
    natural_key TEXT,
    release_year INTEGER GENERATED ALWAYS AS (EXTRACT(YEAR FROM release_date)) STORED
);

CREATE TABLE IF NOT EXISTS genres (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS production_companies (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS keywords (
    id BIGSERIAL PRIMARY KEY,
    keyword TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS people (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    genre_id BIGINT NOT NULL REFERENCES genres(id) ON DELETE CASCADE,
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE IF NOT EXISTS movie_production_companies (
    movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    company_id BIGINT NOT NULL REFERENCES production_companies(id) ON DELETE CASCADE,
    PRIMARY KEY (movie_id, company_id)
);

CREATE TABLE IF NOT EXISTS movie_keywords (
    movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    keyword_id BIGINT NOT NULL REFERENCES keywords(id) ON DELETE CASCADE,
    PRIMARY KEY (movie_id, keyword_id)
);

CREATE TABLE IF NOT EXISTS movie_cast (
    movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    person_id BIGINT NOT NULL REFERENCES people(id) ON DELETE CASCADE,
    character_name TEXT,
    cast_order INTEGER,
    credit_id TEXT,
    UNIQUE (movie_id, person_id, character_name, cast_order)
);

CREATE TABLE IF NOT EXISTS movie_crew (
    movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    person_id BIGINT NOT NULL REFERENCES people(id) ON DELETE CASCADE,
    department TEXT,
    job TEXT,
    credit_id TEXT,
    UNIQUE (movie_id, person_id, department, job)
);

CREATE TABLE IF NOT EXISTS movie_recommendations (
    movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    recommended_movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    rank INTEGER,
    UNIQUE (movie_id, recommended_movie_id)
);

CREATE TABLE IF NOT EXISTS movie_source_map (
    id BIGSERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    source_key TEXT NOT NULL,
    movie_id BIGINT NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
    UNIQUE (source, source_key)
);
