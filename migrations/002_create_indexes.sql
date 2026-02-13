-- Indexes for performance (aligned with api/db/schema.sql)

CREATE INDEX IF NOT EXISTS idx_movies_language ON movies(language_code);
CREATE INDEX IF NOT EXISTS idx_movies_release_year ON movies(release_year);
CREATE INDEX IF NOT EXISTS idx_movies_vote_average ON movies(vote_average);
CREATE INDEX IF NOT EXISTS idx_movies_popularity ON movies(popularity DESC);

CREATE INDEX IF NOT EXISTS idx_movies_title_trgm ON movies USING gin(title gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_movies_search
    ON movies USING gin(to_tsvector('english', title || ' ' || COALESCE(overview, '')));

CREATE INDEX IF NOT EXISTS idx_movie_genres_movie ON movie_genres(movie_id);
CREATE INDEX IF NOT EXISTS idx_movie_genres_genre ON movie_genres(genre_id);

CREATE INDEX IF NOT EXISTS idx_movie_credits_movie ON movie_credits(movie_id);

CREATE INDEX IF NOT EXISTS idx_movie_embeddings_vector ON movie_embeddings
    USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);

CREATE INDEX IF NOT EXISTS idx_user_ratings_user ON user_ratings(user_id);
CREATE INDEX IF NOT EXISTS idx_user_ratings_movie ON user_ratings(movie_id);
CREATE INDEX IF NOT EXISTS idx_user_favorites_user ON user_favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_user_favorites_movie ON user_favorites(movie_id);
CREATE INDEX IF NOT EXISTS idx_user_watchlist_user ON user_watchlist(user_id);
CREATE INDEX IF NOT EXISTS idx_user_watchlist_movie ON user_watchlist(movie_id);
CREATE INDEX IF NOT EXISTS idx_user_comments_movie ON user_comments(movie_id);
CREATE INDEX IF NOT EXISTS idx_user_comments_user ON user_comments(user_id);
CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_token ON password_reset_tokens(token);
CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_user ON password_reset_tokens(user_id);
