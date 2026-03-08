CREATE INDEX IF NOT EXISTS idx_user_favorites_user_movie
    ON user_favorites(user_id, movie_id);

CREATE INDEX IF NOT EXISTS idx_user_ratings_user_movie
    ON user_ratings(user_id, movie_id);

CREATE INDEX IF NOT EXISTS idx_user_watchlist_user_movie
    ON user_watchlist(user_id, movie_id);

CREATE INDEX IF NOT EXISTS idx_user_comments_user_movie
    ON user_comments(user_id, movie_id);

CREATE INDEX IF NOT EXISTS idx_user_recommendation_feedback_user_movie
    ON user_recommendation_feedback(user_id, movie_id);
