-- Indexes for query speed

CREATE UNIQUE INDEX IF NOT EXISTS idx_movies_tmdb_id ON movies (tmdb_id);
CREATE INDEX IF NOT EXISTS idx_movies_release_date ON movies (release_date);
CREATE INDEX IF NOT EXISTS idx_movies_release_year ON movies (release_year);
CREATE INDEX IF NOT EXISTS idx_movies_popularity_desc ON movies (popularity DESC);
CREATE INDEX IF NOT EXISTS idx_movies_vote_average_desc ON movies (vote_average DESC);
CREATE INDEX IF NOT EXISTS idx_movies_vote_count_desc ON movies (vote_count DESC);
CREATE INDEX IF NOT EXISTS idx_movies_original_language ON movies (original_language);
CREATE INDEX IF NOT EXISTS idx_movies_natural_key ON movies (natural_key);

CREATE INDEX IF NOT EXISTS idx_movie_genres_genre_movie ON movie_genres (genre_id, movie_id);
CREATE INDEX IF NOT EXISTS idx_movie_keywords_keyword_movie ON movie_keywords (keyword_id, movie_id);
CREATE INDEX IF NOT EXISTS idx_movie_companies_company_movie ON movie_production_companies (company_id, movie_id);
CREATE INDEX IF NOT EXISTS idx_movie_recommendations_movie_rank ON movie_recommendations (movie_id, rank);
